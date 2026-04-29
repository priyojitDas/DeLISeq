import sys
import torch
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from DeLISeq import model

def load_default(model_path):
    model_name = 'CRLModel'
    model_ = get_model(model_name)
    load_checkpoint(model_, model_path)
    return model_

def get_model(model_name):
    ModelClass = getattr(model, model_name)
    model_ = ModelClass()
    return model_

def load_checkpoint(model_, model_path):
    print('Loading weights')
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model_.to(device)

    checkpoint = torch.load(model_path, map_location=device)
    model_weights = checkpoint['state_dict']
    model_weights_filtered = {}
    # Edit keys
    for key in list(model_weights):
        if not key.startswith('model.block.fc'):
            model_weights_filtered[key.replace('model.', '')] = model_weights.pop(key)
    model_.load_state_dict(model_weights_filtered)
    model_.eval()
    return model_

if __name__ == '__main__':
    main()
