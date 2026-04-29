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
    for ch in [args.chromosomePredict]:
        pred_arr = None
        mat = np.load(inpath+'_chr%s_onehot.npy' % str(ch))
        
        batch_s = 1024
        n_batch = int(np.ceil(mat.shape[0] / batch_s))
        pred_arr = None
        for i in range(n_batch):
            print(i,n_batch)
            seqs = mat[i*batch_s:(i+1)*batch_s]
            seqs = torch.tensor(np.array(seqs),dtype=torch.float)
            preds = model(seqs.to(device)).detach().cpu().numpy()
            if pred_arr is None:
                pred_arr = preds
            else:
                pred_arr = np.concatenate([pred_arr,preds],axis=0)
        
        np.save(outpath+'/'+inpath.split('/')[-1].split('.')[0]+'_chr%s_onehot.predicted.bp' % str(ch),pred_arr)

    print('finished...')
