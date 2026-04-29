import pandas as pd
import numpy as np
import sys

fastapath = sys.argv[1]
outpath = sys.argv[2]
assembly = sys.argv[3]
slide = int(sys.argv[4])

if assembly in ['hg19','hg38']:
    chrm = [_ for _ in range(1,23)]
elif assembly in ['mm9','mm10']:
    chrm = [_ for _ in range(1,20)]
else:
    print("No assembly found...")
    print("Exiting...")
    sys.exit()

for ch in chrm:
    fa = open(fastapath+'/chr%d.fa' % ch).read()[len("chr"+str(ch))+1:].replace('\r','').replace('\n','')
    size = len(fa)
    n_windows = int(size / slide) - 1
    start = np.arange(n_windows)*slide
    end = start + 1024
    cposdf = pd.DataFrame({'chr':"chr"+str(ch),"start":start,"end":end})
    cposdf.to_csv(outpath+'/'+assembly+'.chr%d.windows.slide%d.bed' % (ch,slide),header=None,sep='\t',index=None)


