import torch
import torch.nn as nn
import numpy as np
import copy

class Flatten(nn.Module):

    def forward(self, input):
        return input.reshape(input.size(0), -1)

class CNNResLSTM(nn.Module):

    def __init__(self):
        super(CNNResLSTM, self).__init__()

        self.cnn1 = nn.Sequential(
            nn.Conv1d(5, 64, kernel_size=3, padding=1, stride=2),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(64),
            nn.Dropout(p=0.01),

            nn.Conv1d(64, 128, kernel_size=3, padding=1, stride=2),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(128),
            nn.Dropout(p=0.15),
        )

        self.lstm1 = nn.LSTM(128, 128, num_layers=2, batch_first=True, bidirectional=True, proj_size=32, dropout=0.15)
        self.lstm2 = nn.LSTM(64, 64, num_layers=2, batch_first=True, bidirectional=True, proj_size=32, dropout=0.15)

        self.fltn = nn.Sequential(
            Flatten(),
            nn.Linear(8192, 1024),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(1024)
        
        )

        self.cnn2 = nn.Sequential(
            nn.Conv1d(64, 32, kernel_size=3, padding=2, stride=2, dilation=2),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(32),
            nn.Dropout(p=0.01),

            nn.Conv1d(32, 16, kernel_size=3, padding=2, stride=2, dilation=2),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(16),
            nn.Dropout(p=0.15),
            
            Flatten(),
            nn.Sigmoid()
        )

        self.relu = nn.ReLU()

    def forward(self, x):
        output = self.cnn1(x)
        output = output.transpose(1,2)
        output = self.lstm1(output)[0]
        output = self.relu(self.lstm2(output)[0]) + output
        output = self.relu(self.lstm2(output)[0]) + output
        output = output.transpose(1,2)
        output = self.cnn2(output)
        return output

class CRLModel(nn.Module):
    def __init__(self):
        super(CRLModel, self).__init__()
        print('Initializing Model')
        self.block = CNNResLSTM()

    def forward(self, x):
        x = x.transpose(1,2)
        x = self.block(x)
        return x

if __name__ == '__main__':
    main()
