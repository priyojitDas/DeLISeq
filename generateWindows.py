import pandas as pd
import numpy as np
import sys

inpath = sys.argv[1]
outpath = sys.argv[2]

width = 1024

df = pd.read_csv(inpath,header=None,sep='\t')

df[df.shape[1]] = df[2] - df[1]
df = df[df[0] != 'chrY']
df = df[df[0] != 'chrX']
df = df[df[0] != 'chrM']

midpos = []
newpos = []

for i in range(df.shape[0]):
    row = df.iloc[i,[0,1,2,-1]].to_list()
    if row[-1] > width:
        parts = int(row[-1] / width)
        for j in range(parts+1):
            if j == parts:
                rowc = [row[0],row[1]+(j*width),row[2],row[2]-row[1]-(j*width)]
            else:
                rowc = [row[0],row[1]+(j*width),row[1]+((j+1)*width),width]
            midpos.append(rowc)
    else:
        midpos.append(row)

for i in range(len(midpos)):
    row = midpos[i]
    if row[-1] % 2 == 0:
        buffer = width - row[-1]
        buffer_d2 = int(buffer / 2)
        newpos.append([row[0],row[1]-buffer_d2,row[2]+buffer_d2])
    else:
        buffer = width - row[-1]
        buffer_d2 = int(buffer / 2)
        newpos.append([row[0],row[1]-buffer_d2-1,row[2]+buffer_d2])

newpos = pd.DataFrame(newpos)

newpos.to_csv(outpath+'/'+inpath.split('/')[-1].split('.')[0]+'_extended.bed',header=None,sep='\t',index=None)

