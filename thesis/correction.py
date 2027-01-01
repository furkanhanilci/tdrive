"""The only trained part: a bounded correction of the frozen plan. Every arm has the same net and the same slots."""
import torch

PARTS = dict(path=24, motion=3, target=2, visual=32, text=45, lane=14)
BLOCKS, _n = {}, 0
for _k, _w in PARTS.items():
    BLOCKS[_k] = slice(_n, _n+_w)
    _n += _w
OPEN = dict(V1=('visual',), V2=('visual', 'text'), V3=('visual', 'text', 'lane'), S0=('text', 'lane'))
HEARD = {k: 'heard' if 'text' in v else 'common' for k, v in OPEN.items()}   # what the frozen planner is told
RAW = 256                                 # image numbers that leave the frozen encoder
LIMITS = dict(push=1.5, side=1.5, curve=.2)   # m/s2 added at most, m sideways at most, 1/m of extra bend at most
KNOTS = (0., 6., 12., 20., 32., 45.)       # m ahead. The extra bend is linear between them and zero at the last one
OUT = 3+len(KNOTS)-1


def size():
    return sum(PARTS.values())


def arm_mask(arm):
    m = torch.zeros(size())
    for k in ('path', 'motion', 'target')+OPEN[arm]:
        m[BLOCKS[k]] = 1.
    return m


class Layer(torch.nn.Module):
    """Starts as no correction at all. Closed slots are zero from the first training step on."""
    def __init__(self, seed, arm='V3'):
        super().__init__()
        self.seed, self.arm = seed, arm
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.net = torch.nn.Sequential(torch.nn.Linear(size(), 64), torch.nn.ReLU(), torch.nn.Linear(64, 32),
                                           torch.nn.ReLU(), torch.nn.Linear(32, OUT))
        torch.nn.init.zeros_(self.net[-1].weight)
        torch.nn.init.zeros_(self.net[-1].bias)
        self.register_buffer('mask', arm_mask(arm))
        self.register_buffer('mean', torch.zeros(size()))
        self.register_buffer('scale', torch.ones(size()))
        # Principal directions of the image features, fitted on the training scenes only.
        self.register_buffer('centre', torch.zeros(RAW))
        self.register_buffer('basis', torch.eye(RAW)[:, :PARTS['visual']].clone())

    def view(self, raw):
        return (torch.as_tensor(raw, dtype=torch.float32)-self.centre)@self.basis

    def forward(self, x):
        return self.net(((x-self.mean)/self.scale).clamp(-5, 5)*self.mask)


class _Bound(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        ctx.save_for_backward(x)
        return x.clamp(-1, 1)

    @staticmethod
    def backward(ctx, g):
        x, = ctx.saved_tensors
        return torch.where(((x > 1) & (g < 0)) | ((x < -1) & (g > 0)), torch.zeros_like(g), g)


def bound(x):
    """Clamp to [-1, 1]. Outside the limit only the way back has a gradient, so a layer neither sticks there nor runs away."""
    return _Bound.apply(x)


def _turn(at, step, size_, bend, want):
    """Extra bend along the plan: what it adds to the position and heading at the distances `want`."""
    grid = torch.arange(0., 90.5, .5, dtype=at.dtype)
    knots = torch.tensor(KNOTS, dtype=at.dtype)
    i = (torch.searchsorted(knots, grid, right=True)-1).clamp(0, len(KNOTS)-2)
    u = ((grid-knots[i])/(knots[i+1]-knots[i])).clamp(0, 1)
    k = torch.cat((LIMITS['curve']*torch.tanh(bend), torch.zeros_like(bend[:, :1])), 1)
    k = k[:, i]*(1-u)+k[:, i+1]*u*(grid < KNOTS[-1])
    area = lambda f: torch.cat((torch.zeros_like(f[:, :1]), (.25*(f[:, 1:]+f[:, :-1])).cumsum(1)), 1)
    extra = area(k)
    j = (torch.searchsorted(at.contiguous(), grid.expand(len(at), -1).contiguous(), right=True)-1).clamp(0, step.shape[1]-1)
    way = step/size_.clamp(min=1e-6)[:, :, None]
    ux, uy = way[:, :, 0].gather(1, j), way[:, :, 1].gather(1, j)
    dx, dy = area(ux*(extra.cos()-1)-uy*extra.sin()), area(ux*extra.sin()+uy*(extra.cos()-1))
    n = (want.detach()/.5).long().clamp(0, len(grid)-2)
    w = (want/.5-n).clamp(0, 1)
    return [f.gather(1, n)*(1-w)+f.gather(1, n+1)*w for f in (dx, dy, extra)]


def bend_plan(path, out):
    """`out` is push in [-1, 1], the shift at 2 and 4 s and the extra bend at five distances, to the right if positive.

    Push -1 stops, 0 keeps the plan, +1 adds the most speed.
    """
    n = len(path)
    t = .5*torch.arange(1, 9, dtype=path.dtype)
    push = bound(out[:, :1])
    near, far = (LIMITS['side']*torch.tanh(out[:, i:i+1]/LIMITS['side']) for i in (1, 2))
    shift = torch.where(t <= 2, near*t/2, near+(far-near)*(t-2)/2)
    xy = torch.cat((torch.zeros(n, 1, 2, dtype=path.dtype), path[:, :, :2]), 1)
    yaw = path[:, -1:, 2]
    xy = torch.cat((xy, xy[:, -1:]+60*torch.stack((yaw.cos(), yaw.sin()), -1)), 1)
    step = (xy[:, 1:]-xy[:, :-1])
    size_ = step.norm(dim=-1)
    at = torch.cat((torch.zeros(n, 1, dtype=path.dtype), size_.cumsum(1)), 1)
    # Two branches, not two clamps: a clamp passes no gradient at exactly zero, where every layer starts.
    want = torch.where(push < 0, at[:, 1:9]*(1+push), at[:, 1:9]+.5*LIMITS['push']*push*t*t)
    i = (torch.searchsorted(at.contiguous(), want.detach().contiguous(), right=True)-1).clamp(0, 8)
    get = lambda a: a.gather(1, i)
    u = (want-get(at[:, :-1]))/get(size_).clamp(min=1e-6)
    pick = lambda a, k: a[:, :, k].gather(1, i)
    dx, dy = pick(step, 0), pick(step, 1)
    x, y = pick(xy[:, :-1], 0)+u*dx, pick(xy[:, :-1], 1)+u*dy
    head = torch.atan2(dy, torch.where((dx == 0) & (dy == 0), torch.ones_like(dx), dx))
    ex, ey, more = _turn(at, step, size_, out[:, 3:], want)
    x, y, head = x+ex, y+ey, head+more
    # No sideways jump while the car stands.
    shift = shift*(want/3.).clamp(max=1.)
    return torch.stack((x-shift*head.sin(), y+shift*head.cos(), head), -1)


def save(layer, path, info):
    torch.save(dict(info, seed=layer.seed, arm=layer.arm, state=layer.state_dict()), path)


def load(path):
    d = torch.load(path, map_location='cpu', weights_only=True)
    layer = Layer(d['seed'], d['arm'])
    layer.load_state_dict(d.pop('state'), strict=True)
    return layer.eval(), d
