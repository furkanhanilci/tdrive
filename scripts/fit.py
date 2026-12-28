import json,gzip,csv,numpy as np
def read(name):
    return json.load(gzip.open('records/bench/'+name+'.json.gz'))
def fit():
    train,valid=read('calib_reset'),read('valid')
    maps={}
    with open('reports/benchmarks/inverse.csv','w') as f:
        w=csv.writer(f);w.writerow('mode speed fit_frames valid_frames abs_p50 abs_p95 abs_max'.split())
        for k in ('gas','brake','steer'):
            maps[k]=[]
            for v in range(2,15,2):
                def cells(data):
                    a=np.array([r[1:] for r in data if r[:2]==[k,v]]).reshape(10,8,-1)[5:,:,:]
                    assert (a[:,:,-1]==3).all()
                    return a[:,:,5 if k=='steer' else 4],a[:,:,1]
                x,y=cells(train)
                table=sorted(zip(np.median(x,0),y[0]))
                if k=='steer':table.insert(0,(0.,0.))
                maps[k].append(table)
                a,b=cells(valid)
                err=abs(np.interp(a,*np.array(table).T)-b)
                w.writerow([k,v,x.size,a.size,*np.percentile(err,[50,95,100])])
    with open('configs/map.json','w') as f:json.dump(maps,f,indent=1)
if __name__=='__main__':fit()
