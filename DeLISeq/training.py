import sys
import numpy as np
import torch
from torch.nn import functional as F
import argparse
import torch.utils.data as data
import pytorch_lightning as pl
import pytorch_lightning.callbacks as callbacks
import pl_bolts
from torchmetrics.classification import BinaryAccuracy, BinaryAUROC, BinaryPrecision, BinaryRecall, BinaryAveragePrecision, BinaryConfusionMatrix
from DeLISeq import model

def start_training(train_samples, train_target, val_samples, val_target, outpath):

    epochs = 150
    n_gpus = 1
    stop_early = callbacks.EarlyStopping(monitor='val_loss', min_delta=0.00, patience=10, verbose=False, mode="min")
    model_outs = callbacks.ModelCheckpoint(dirpath='%s/models' % (outpath), save_top_k=100, monitor='val_loss')
    learning_rate_m = callbacks.LearningRateMonitor(logging_interval='epoch')

    save_csv = pl.loggers.CSVLogger(save_dir = '%s/csv' % (outpath))
    all_loggers = save_csv
    
    # Assign seed
    pl.seed_everything(12345, workers=True)
    tr_module = TrainModule()
    trainer = pl.Trainer(strategy='ddp', accelerator="gpu", devices=n_gpus, gradient_clip_val=1, logger = all_loggers,callbacks = [stop_early, model_outs, learning_rate_m], max_epochs = epochs)
    train_dataloader, val_dataloader = tr_module.get_dataloader(n_gpus, train_samples, train_target, val_samples, val_target)
    trainer.fit(tr_module, train_dataloader, val_dataloader)

class TrainModule(pl.LightningModule):
    
    def __init__(self):
        super().__init__()
        self.model = self.get_model()
        self.save_hyperparameters()
        self.acc = BinaryAccuracy()
        self.val_acc = BinaryAccuracy()
        self.val_pre = BinaryPrecision()
        self.val_rec = BinaryRecall()
        self.val_ap = BinaryAveragePrecision()

    def forward(self, x):
        return self.model(x)
    
    def training_step(self, batch, batch_idx):
        tr_s, te_s, _s = batch
        outputs = self(tr_s)
        loss = F.binary_cross_entropy(outputs, te_s)
        accuracy = self.acc(outputs, te_s)
        metrics = {'train_step_loss': loss, 'train_step_acc': accuracy}
        self.log_dict(metrics, batch_size = tr_s.shape[0], prog_bar=True)
        return loss

    def validation_step(self, batch, batch_idx):
        tr_s, te_s, _s = batch
        outputs = self(tr_s)
        loss = F.binary_cross_entropy(outputs, te_s)
        self.val_acc.update(outputs, te_s)
        self.val_pre.update(outputs, te_s)
        self.val_rec.update(outputs, te_s)
        self.val_ap.update(outputs, te_s.to(torch.int64))
        return loss

    def on_training_epoch_end(self, step_outputs):
        step_outputs = [out['train_step_loss'] for out in step_outputs]
        train_loss = torch.tensor(step_outputs).mean()
        metrics = {'train_loss' : train_loss}
        self.log_dict(metrics, prog_bar=True)

    def validation_epoch_end(self, step_outputs):
        val_loss = torch.tensor(step_outputs).mean()
        val_accuracy = self.val_acc.compute()
        val_precision = self.val_pre.compute()
        val_recall = self.val_rec.compute()
        val_ap = self.val_ap.compute()
        metrics = {'val_acc' : val_accuracy, 'val_loss' : val_loss, 'val_pre': val_precision, 'val_rec': val_recall, 'val_ap':val_ap}
        self.log_dict(metrics, prog_bar=True)
        self.val_acc.reset()
        self.val_pre.reset()
        self.val_rec.reset()
        self.val_ap.reset()

    def configure_optimizers(self):
        optimizer = torch.optim.Adam(self.parameters(), 
                                     lr = 1e-3,
                                     weight_decay = 1e-5)

        scheduler = pl_bolts.optimizers.lr_scheduler.LinearWarmupCosineAnnealingLR(optimizer, warmup_epochs=10, max_epochs=150)
        scheduler_config = {
            'scheduler': scheduler,
            'interval': 'epoch',
            'frequency': 1,
            'monitor': 'val_loss',
            'strict': True,
            'name': 'WarmupCosineAnnealing',
        }
        return {'optimizer' : optimizer, 'lr_scheduler' : scheduler_config}

    def get_dataloader(self, gpus, train_samples, train_target, val_samples, val_target):
        batch_size = 1024
        num_workers = int(16 / gpus) 

        train_samples = np.array(train_samples,dtype='float32')
        train_target = np.array(train_target,dtype='float32')
        val_samples = np.array(val_samples,dtype='float32')
        val_target = np.array(val_target,dtype='float32')

        train_set = data.TensorDataset(torch.from_numpy(train_samples), torch.from_numpy(train_target), torch.from_numpy(np.arange(train_samples.shape[0])))
        val_set = data.TensorDataset(torch.from_numpy(val_samples), torch.from_numpy(val_target), torch.from_numpy(np.arange(val_samples.shape[0])))

        train_loader = data.DataLoader(train_set, shuffle=True, batch_size=batch_size, num_workers=num_workers, pin_memory=True, prefetch_factor=1, persistent_workers=True)
        val_loader = data.DataLoader(val_set, shuffle=False, batch_size=batch_size, num_workers=num_workers, pin_memory=True, prefetch_factor=1, persistent_workers=True)

        return train_loader, val_loader

    def get_model(self):
        model_ = model.CRLModel()
        return model_

