from __future__ import print_function
import argparse as ap
from math import log10
import argparse
from DeLISeq import training
import numpy as np
import pickle
from sklearn.model_selection import train_test_split

np.random.seed(12345)

def dataloader_samples(ps_prefix, ns_prefix, psnc_prefix, ch, mode):

    ps = np.load(ps_prefix+'_chr%d_onehot.npy' % ch)
    ps = np.nan_to_num(ps)

    ps_t = np.load(ps_prefix+'_chr%d_target_onehot.npy' % ch)
    ps_t = np.nan_to_num(ps_t)

    psnc = np.load(psnc_prefix+'_chr%d_onehot.npy' % ch)
    psnc = np.nan_to_num(psnc)

    psnc_t = np.load(psnc_prefix+'_chr%d_target_onehot.npy' % ch)
    psnc_t = np.nan_to_num(psnc_t)

    if mode == 'RL':
        ns = np.load(ns_prefix+'_chr%d_onehot.npy' % ch)
        ns = np.nan_to_num(ns)
        
        ns_t = np.load(ns_prefix+'_chr%d_target_onehot.npy' % ch)
        ns_t = np.nan_to_num(ns_t)
    
        return np.concatenate([ps,ns,psnc],axis=0), np.concatenate([ps_t,ns_t,psnc_t],axis=0)
    else:
        return np.concatenate([ps,psnc],axis=0), np.concatenate([ps_t,psnc_t],axis=0)

def main(args):
   
    train_chrm = [_ for _ in range(1,23)]
    train_chrm.remove(args.chromosomeVal)
    train_chrm.remove(args.chromosomeTest)

    val_chrm = [args.chromosomeVal]
    test_chrm = [args.chromosomeTest]

    samples = None
    val_samples = None
    target = None
    val_target = None

    for ch in train_chrm: 
        samples_t, target_t  = dataloader_samples(args.ps_path, args.ns_path, args.psnc_path, ch, args.mode)
        if samples is None:
            samples = samples_t
            target = target_t
        else:
            samples = np.concatenate([samples,samples_t],axis=0)
            target = np.concatenate([target,target_t],axis=0)

    val_samples, val_target = dataloader_samples(args.ps_path, args.ns_path, args.psnc_path, val_chrm[0], args.mode)

    print(samples.shape)
    print(val_samples.shape)
    print(target.shape)
    print(val_target.shape)

    print('start training...')
    
    training.start_training(samples,target,val_samples,val_target,args.outmodel)

    print('finished...')
