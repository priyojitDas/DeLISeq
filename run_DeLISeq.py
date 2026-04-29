#!/usr/bin/env python
import argparse, sys
from DeLISeq import train_step, predict_chromosome, predict_regions
def getargs():
    ## Construct an ArgumentParser object for command-line arguments
    parser = argparse.ArgumentParser(description='''Train CNNResLSTM model with genomic sequence data and make predictions of R-loop with the model.''',
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    subparsers = parser.add_subparsers(dest='subcommands')

    if sys.argv[1] == 'train':
        subtrain = subparsers.add_parser('train',
                help='''Train CNNResLSTM model per chromosome''')
        subtrain.set_defaults(func=train_step.main)
        subtrain.add_argument('-ip', '--ps_path',
                         help = 'path to empirical positive samples files.', type = str)
        subtrain.add_argument('-in', '--ns_path',
                         help = 'path to empirical negative samples files.', type = str)
        subtrain.add_argument('-ipn', '--psnc_path',
                         help = 'path to predicted positive samples files.', type = str)
        subtrain.add_argument('-m', '--mode',
                         help = 'RL or G4 model to train.', type = str)
        subtrain.add_argument('-cVal', '--chromosomeVal',
                         help = 'choose one chromosome to do the model validation.',
                         type = int, default = 1)
        subtrain.add_argument('-cTest', '--chromosomeTest',
                         help = 'choose one chromosome to do the model testing.',
                         type = int, default = 2)
        subtrain.add_argument('-o', '--outmodel',
                         help = 'output model name.',
                         type = str, default = 'model')
        subtrain.add_argument('-l', '--log',
                         help = 'output log file. default = train_log.txt',
                         type = str, default = 'train_log' )

    elif sys.argv[1] == 'predict_region':
        subpredict_reg = subparsers.add_parser('predict_region',
                help='''Predict CNNResLSTM model per region''')
        subpredict_reg.set_defaults(func=predict_regions.main)
        subpredict_reg.add_argument('-i', '--inpath',
                         help = 'path to input files.', type = str)
        subpredict_reg.add_argument('-o', '--outpath',
                         help = 'path to output files.', type = str)
        subpredict_reg.add_argument('-m', '--model',
                         help = 'path to a model file.', type = str)
        subpredict_reg.add_argument('-cPred','--chromosomePredict',
                         type = str, required=True)

    elif sys.argv[1] == 'predict_chromosome':
        subpredict_chr = subparsers.add_parser('predict_chromosome',
                help='''Predict CNNResLSTM model per chromosome''')
        subpredict_chr.set_defaults(func=predict_chromosome.main)
        subpredict_chr.add_argument('-i', '--inpath',
                         help = 'path to input files.', type = str)
        subpredict_chr.add_argument('-o', '--outpath',
                         help = 'path to output files.', type = str)
        subpredict_chr.add_argument('-sp', '--species',
                         help = 'species of interest.', type = str)
        subpredict_chr.add_argument('-m', '--model',
                         help = 'path to a model file.', type = str)
        subpredict_chr.add_argument('-sl', '--slide',
                         help = 'sliding width.', type = int)
        subpredict_chr.add_argument('-cPred','--chromosomePredict',
                         type = str, required=True)

    ## Parse the command-line arguments
    commands = sys.argv[1:]
    if ((not commands) or ((commands[0] in ['train', 'predict_region', 'predict_chromosome'])
        and len(commands) == 1)):
        commands.append('-h')
    args = parser.parse_args(commands)
    
    return args, commands

def run():
    # Parse Arguments
    args, commands = getargs()
    # Improve the performance if you don't want to run it
    if commands[0] not in ['-h','--help']:
        args.func(args)

if __name__ == '__main__':
    run()
