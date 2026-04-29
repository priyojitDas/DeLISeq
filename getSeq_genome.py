import pandas as pd
import numpy as np
import pickle as pkl
import sys

np.random.seed(12345)

def one_hot_encode_dna(sequence):
    mapping = {'A': [1, 0, 0, 0, 0],
               'C': [0, 1, 0, 0, 0],
               'G': [0, 0, 1, 0, 0],
               'T': [0, 0, 0, 1, 0],
               'N': [0, 0, 0, 0, 1]}

    encoded_sequence = [mapping[base] for base in sequence]
    return np.array(encoded_sequence)

inpath = sys.argv[1]
outpath = sys.argv[2]
fastapath = sys.argv[3]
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

for ch in chrm:
    print("chr"+str(ch))
    fa = open(fastapath+'/chr%d.fa' % ch).read()[len("chr"+str(ch))+1:].replace('\r','').replace('\n','')
    cdf = pd.read_csv(inpath+'/%s.chr%d.windows.slide%d.bed' % (assembly,ch,slide),header=None,sep='\t')
    batch_s = int(sys.argv[6])
    n_batch = int(np.ceil(cdf.shape[0] / batch_s))
    for i in range(n_batch):
        tdf = cdf.iloc[(i*batch_s):(i+1)*batch_s,:]
        seqs = []
        for _ in range(tdf.shape[0]):
            row = tdf.iloc[_,[0,1,2]].to_list()
            seq = fa[int(row[1]):int(row[2])]
            seq01 = one_hot_encode_dna(seq.upper())
            seqs.append(seq01)
        seqs = np.array(seqs)
        np.save(outpath+'/%s.chr%d.windows.slide%d.batch_%d.onehot' % (assembly,ch,slide,i+1),seqs)

