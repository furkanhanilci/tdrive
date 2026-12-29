"""Single producer, synchronous single consumer. Unix socket is the ownership barrier."""
import mmap,os,struct
from pathlib import Path
import numpy as np

SHAPES=((540,960,4),)+((216,384,4),)*5
HEADER=struct.Struct('<QQQ')
CAPACITY=HEADER.size+sum(int(np.prod(s)) for s in SHAPES)+256000

class FrameBus:
    def __init__(self,path,producer):
        self.path=Path(path)
        self.producer=producer
        flags=(os.O_RDWR|os.O_CREAT|os.O_EXCL if producer else os.O_RDONLY)|os.O_NOFOLLOW
        fd=os.open(path,flags,0o600)
        try:
            if producer:os.ftruncate(fd,CAPACITY)
            stat=os.fstat(fd)
            if stat.st_uid!=os.getuid() or stat.st_size!=CAPACITY or stat.st_mode&0o077:
                raise PermissionError('frame bus')
            self.mem=mmap.mmap(fd,CAPACITY,access=mmap.ACCESS_WRITE if producer else mmap.ACCESS_READ)
        finally:os.close(fd)
        self.last=-1
    def publish(self,frame,images,radar):
        if not self.producer or frame<=self.last or len(images)!=6 or len(radar)>256000 or len(radar)%16:
            raise ValueError('capture')
        pos=HEADER.size
        for shape,image in zip(SHAPES,images):
            if image.shape!=shape or image.dtype!=np.uint8:raise ValueError('camera')
            end=pos+image.nbytes
            self.mem[pos:end]=memoryview(image).cast('B')
            pos=end
        self.mem[pos:pos+len(radar)]=radar
        HEADER.pack_into(self.mem,0,frame,pos,len(radar))
        self.last=frame
    def consume(self,frame,count):
        f,offset,n=HEADER.unpack_from(self.mem)
        if self.producer or f!=frame or frame<=self.last or n!=count or n>256000 or n%16 or offset!=CAPACITY-256000:
            raise ValueError('stale capture')
        pos=HEADER.size
        images=[]
        for shape in SHAPES:
            a=np.ndarray(shape,np.uint8,buffer=self.mem,offset=pos)
            images.append(a)
            pos+=a.nbytes
        self.last=frame
        return images,memoryview(self.mem)[offset:offset+n]
    def close(self):
        if self.producer:self.path.unlink(missing_ok=True)
        self.mem.close()
