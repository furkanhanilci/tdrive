from legacy import Legacy
import numpy as np
l=Legacy()
for j in range(4):
    print(l.step(j,[0.]*7,50,[],np.array([[x,0.] for x in range(31)]),(0,0,0),None,np.zeros((540,960,4),np.uint8),90+j))
l.close()
