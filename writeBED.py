import pandas as pd
import numpy as np
import pyBigWig as pbw
import sys

inbed = sys.argv[1]
signalfile = sys.argv[2]
outbed = sys.argv[3]
assembly = sys.argv[4]
slide = int(sys.argv[5])

if assembly in ['hg19','hg38']:
    chrm = [_ for _ in range(1,23)]
elif assembly in ['mm9','mm10']:
    chrm = [_ for _ in range(1,20)]
else:
    print("No assembly found...")
    print("Exiting...")
    sys.exit()

bw = pbw.open(signalfile)

for ch in [21]:#chrm:
    n = bw.chroms("chr"+str(ch))
    pred_arr = np.zeros(n,dtype='float')
    df = pd.read_csv(inbed+'/%s.chr%d.windows.slide%d.bed' % (assembly,ch,slide),header=None,sep='\t')
    pred = np.load(inbed+'/%s.chr%d.windows.slide%d.predicted.bp.npy' % (assembly,ch,slide))
    count = np.zeros(n,dtype='int')
    for i in range(df.shape[0]):
        count[df.iloc[i,1]:df.iloc[i,2]] += 1
        pred_arr[df.iloc[i,1]:df.iloc[i,2]] += pred[i]
    pred_arr = np.divide(pred_arr,count)
    pred_arr = np.nan_to_num(pred_arr)
    
    pred_arr = np.array(pred_arr >= 0.5,dtype='int32')

    pos_x = []
    flag = False
    for i in range(pred_arr.shape[0]):
        if pred_arr[i]:
            if not flag:
                flag = True
                pos_x.append(i)
        else:
            if flag:
                flag = False
                pos_x.append(i-1)
    vals = []
    for i in range(int(len(pos_x)/2)):
        vals.append(['chr'+str(ch),pos_x[2*i],pos_x[(2*i)+1]+1])

    df = pd.DataFrame(vals)
    df.to_csv(outbed+'/chr'+str(ch)+'_'+assembly+'_predicted.bed',header=None,sep='\t',index=None)

