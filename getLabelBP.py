import pandas as pd
import numpy as np
import pickle as pkl
import pyBigWig as pbw
import sys

np.random.seed(12345)

inpath = sys.argv[1]
outpath = sys.argv[2]
fastapath = sys.argv[3]
signalpath = sys.argv[4]
assembly = sys.argv[5]

if assembly in ['hg19','hg38']:
    chrm = [_ for _ in range(1,23)]
elif assembly in ['mm9','mm10']:
    chrm = [_ for _ in range(1,20)]
else:
    print("No assembly found...")
    print("Exiting...")
    sys.exit()

df = pd.read_csv(inpath,header=None,sep='\t')
bw = pbw.open(signalpath)

for ch in chrm:
    signals = []
    print("chr",ch)
    fa = open(fastapath+'/chr%d.fa' % ch).read()[len("chr"+str(ch))+1:].replace('\r','').replace('\n','')
    cdf = df[df[0] == 'chr'+str(ch)]
    for i in range(0,cdf.shape[0]):
        row = cdf.iloc[i,[0,1,2]].to_list()
        signal01 = np.array(bw.values("chr"+str(ch),row[1],row[2]))
        signals.append(signal01)
    signals = np.array(signals)
    np.save(outpath+'/'+inpath.split('/')[-1].split('.')[0]+'_chr%d_target_onehot' % ch,signals)

