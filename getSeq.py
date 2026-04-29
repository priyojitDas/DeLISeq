import pandas as pd
import numpy as np
import pickle as pkl
import random
import sys

random.seed(12345)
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

if assembly in ['hg19','hg38']:
    chrm = [_ for _ in range(1,23)]
elif assembly in ['mm9','mm10']:
    chrm = [_ for _ in range(1,20)]
else:
    print("No assembly found...")
    print("Exiting...")
    sys.exit()

df = pd.read_csv(inpath,header=None,sep='\t')

for ch in chrm:
    seqs = []
    print("chr"+str(ch))
    fa = open(fastapath+'/chr%d.fa' % ch).read()[len("chr"+str(ch))+1:].replace('\r','').replace('\n','')
    cdf = df[df[0] == 'chr'+str(ch)]
    for i in range(0,cdf.shape[0]):
        row = cdf.iloc[i,[0,1,2]].to_list()
        seq = fa[int(row[1]):int(row[2])]
        seq01 = one_hot_encode_dna(seq.upper())
        seqs.append(seq01)
    seqs = np.array(seqs)
    np.save(outpath+'/'+inpath.split('/')[-1].split('.')[0]+'_chr%d_onehot' % ch,seqs)

