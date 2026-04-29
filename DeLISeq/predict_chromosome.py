import argparse
import numpy as np
import pandas as pd
import pickle
import torch
import matplotlib.pyplot as plt
from DeLISeq.model_utils import load_default
import math

def one_hot_encode_dna(sequence):
    mapping = {'A': [1, 0, 0, 0, 0],
               'C': [0, 1, 0, 0, 0],
               'G': [0, 0, 1, 0, 0],
               'T': [0, 0, 0, 1, 0],
               'N': [0, 0, 0, 0, 1]}

    encoded_sequence = [mapping[base] for base in sequence]
    return np.array(encoded_sequence)


def main(args):

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = load_default(args.model)
    inpath = args.inpath
    outpath = args.outpath
    assembly = args.assembly
    for ch in [args.chromosomePredict]:
        pred_arr = None
        df = pd.read_csv(inpath+'/%s.chr%s.windows.slide%d.bed' % (args.assembly,ch,args.slide), header=None,sep='\t')
        batch_s = 1024
        n_batch = int(np.ceil(df.shape[0] / batch_s))
        pred_arr = None
        for i in range(n_batch):
            print(i,n_batch)
            seqs = np.load(inpath+'/%s.chr%s.windows.slide%d.batch_%d.onehot.npy' % (args.assembly,ch,args.slide,i+1))
            seqs = torch.tensor(np.array(seqs),dtype=torch.float)
            preds = model(seqs.to(device)).detach().cpu().numpy()
            if pred_arr is None:
                pred_arr = preds
            else:
                pred_arr = np.concatenate([pred_arr,preds],axis=0)
        np.save(outpath+'/%s.chr%s.windows.slide%d.predicted.bp' % (args.assembly,ch,args.slide),pred_arr)

    print('finished...')
