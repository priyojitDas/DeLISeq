DeLISeq is a DNA sequence based deep learning model that predicts R-loop/G4 formation probabilities. The predictions made by DeLISeq are not cell-type specific in nature. DeLISeq also has the ability to predict the effect of different genomic structural rearrangements, such as mutations, insertions, and deletions on the R-loop/G4 formation probabilities by performing _in silico_ genetic perturbations.

**Dependencies and installation**

**Create environment**

Create a new conda environment for DeLISeq using the given _deliseq_environment.yml_ file. But before that, please make sure you have already installed anaconda or mini-conda.
```
conda env create -f deliseq_environment.yml
conda activate deliseqmodel
```
**R-loop/G4 occurrence data**

Experimental cell-type non-specific R-loop/G4 sites data is needed for training. We recommend transforming the occurrence data to binary level (1: presence of R-loop/G4 and 0: absence of R-loop/G4) and further converting to BigWig file.

**Training model**

**Data preprocessing**

**1\. Process positive data**

1a. Use _generateWindows.py_ to extend the R-loop/G4 sites depending on their length to match 1,024-bp window size.
```
python generateWindows.py bedfile outputpath_

# bedfile: bed file containing location of experimentally observed R-loop/G4 sites
# outputpath: location of output directory
```
for R-loop: ```python generateWindows.py ./files/human_hg19_RL_pos.bed ./RLdata```

for G4: ```python generateWindows.py ./files/human_hg19_G4_pos.bed ./G4data```

1b. Next, use _getSeqOnehot.py_ to convert DNA sequences from 1,024-bp sized windows to a five channel vector representing 'ATCGN' using one-hot encoding technique.
```
python getSeqOnehot.py bedfile outputpath fastapath assembly

# bedfile: bed file containing 1,024-bp sized location of experimentally observed R-loop/G4 sites from previous step 1a
# outputpath: location of output directory
# fastapath: location of directory containing specific fasta sequences
# assembly: genomic assembly
```
for R-loop: ```python getSeqOnehot.py ./RLdata/human_hg19_RL_pos_extended.bed ./RLdata ./hg19fasta hg19```

for G4: ```python getSeqOnehot.py ./G4data/human_hg19_G4_pos_extended.bed ./G4data ./hg19fasta hg19```

1c. Finally, use _getLabelBP.py_ to fetch experimentally observed R-loop/G4 sites signal corresponding to 1,024-bp sized windows.
```
python getLabelBP.py bedfile outputpath fastapath bigwigpath assembly

# bedfile: bed file containing 1,024-bp sized location of experimentally observed R-loop/G4 sites from previous step 1a
# outputpath: location of output directory
# fastapath: location of directory containing specific fasta sequences
# bigwigpath: bigWig file for experimentally observed R-loop/G4 sites data
# assembly: genomic assembly
```
for R-loop: ```python getLabelBP.py ./RLdata/human_hg19_RL_pos_extended.bed ./RLdata ./hg19fasta ./files/human_hg19_RL_pos.bw hg19```

for G4: ```python getLabelBP.py ./G4data/human_hg19_G4_pos_extended.bed ./RLdata ./hg19fasta ./files/human_hg19_G4_pos.bw hg19```

**2\. Process negative data**

2a. Use _getSeqOnehot.py_ to convert DNA sequences from random 1,024-bp sized non-R-loop windows (non-overlapping to positive samples) to a five channel vector representing 'ATCGN' using one-hot encoding technique.
```
python getSeqOnehot.py bedfile outputpath fastapath assembly

# bedfile: bed file containing 1,024-bp sized location of random non-R-loop sites
# outputpath: location of output directory
# fastapath: location of directory containing specific fasta sequences
# assembly: genomic assembly

python getSeqOnehot.py ./RLdata/human_hg19_RL_randomneg.bed ./RLdata ./hg19fasta hg19
```
2b. Use _getLabelBP.py_ to fetch experimentally observed R-loop/G4 sites signal corresponding to 1,024-bp sized non-R-loop random windows.
```
python getLabelBP.py bedfile outputpath fastapath bigwigpath assembly

# bedfile: bed file containing 1,024-bp sized location of random non-R-loop sites
# outputpath: location of output directory
# fastapath: location of directory containing specific fasta sequences
# bigwigpath: bigWig file for experimentally observed R-loop sites data
# assembly: genomic assembly

python getLabelBP.py ./RLdata/human_hg19_RL_falsepos_extended.bed ./RLdata ./hg19fasta ./files/human_hg19_RL_pos.bw hg19
```
**3\. Process false positive data**

3a. Use _generateWindows.py_ to extend the false positive R-loop/G4 sites depending on their length to match 1,024-bp window size.
```
python generateWindows.py bedfile outputpath

# bedfile: bed file containing location of false positive R-loop/G4 sites
# outputpath: location of output directory
```
for R-loop: ```python generateWindows.py ./files/human_hg19_RL_falsepos.bed ./RLdata```

for G4: ```python generateWindows.py ./files/human_hg19_G4_falsepos.bed ./G4data```

3b. Next, use _getSeqOnehot.py_ to convert DNA sequences from 1,024-bp sized windows to a five channel vector representing 'ATCGN' using one-hot encoding technique.
```
python getSeqOnehot.py bedfile outputpath fastapath assembly

# bedfile: bed file containing location of false positive R-loop/G4 sites from previous step 3a
# outputpath: location of output directory
# fastapath: location of directory containing specific fasta sequences
# assembly: genomic assembly
```
for R-loop: ```python getSeqOnehot.py ./RLdata/human_hg19_RL_falsepos_extended.bed ./RLdata ./hg19fasta hg19```

for G4: ```python getSeqOnehot.py ./G4data/human_hg19_G4_falsepos_extended.bed ./G4data ./hg19fasta hg19```

3c. Finally, use _getLabelBP.py_ to fetch experimentally observed R-loop/G4 sites signal corresponding to 1,024-bp sized windows.
```
python getLabelBP.py bedfile outputpath fastapath bigwigpath assembly

# bedfile: bed file containing location of false positive R-loop/G4 sites from previous step 1a
# outputpath: location of output directory
# fastapath: location of directory containing specific fasta sequences
# bigwigpath: bigWig file for experimentally observed R-loop/G4 sites data
# assembly: genomic assembly
```
for R-loop: ```python getLabelBP.py ./RLdata/human_hg19_RL_falsepos_extended.bed ./RLdata ./hg19fasta ./files/human_hg19_RL_pos.bw hg19```

for G4: ```python getLabelBP.py ./G4data/human_hg19_G4_falsepos_extended.bed ./G4data ./hg19fasta ./files/human_hg19_G4_pos.bw hg19```

**Training**

Use _run_DeLISeq.py_ to train a model. For example, to train the model for human hg19 R-loop data, the command will be:

for R-loop:``` python run_DeLISeq.py train -ip ./RLdata/human_hg19_RL_pos_extended -in ./RLdata/human_hg19_RL_randomneg -ipn ./RLdata/human_hg19_RL_falsepos_extended -m RL -o model_deliseq_xrloop```

for G4: ```python run_DeLISeq.py train -ip ./G4data/human_hg19_G4_pos_extended -in None -ipn ./G4data/human_hg19_G4_falsepos_extended -m G4 -o model_deliseq_xg4```
```
# -ip: path of the model positive R-loop/G4 input data
# -in: path of the model negative R-loop input data
# -ipn: path of the model false positive R-loop/G4 input data
# -m: mode of training: R-loop or G4
# -o: path to model output directory
```
After training, use the _metrics.csv_ file located inside the _./model_deliseq_xrloop/csv/lightning_logs/version_0/_ (for R-loop) or _./model_deliseq_xg4/csv/lightning_logs/version_0/_ (for G4) directory to pick the respective best model.

The human hg19 reference genome training data are available under the _./files_ directory. The pretrained model weight for R-loop (_epoch=51-step=11544.ckpt_) and G4 (_epoch=100-step=64438.ckpt_) for hg19 genome can be downloaded from <https://www.dropbox.com/scl/fo/d48a7odl04paqm4eomj3t/AFirXKEZMunevky11n8tDxE?rlkey=ccps5iccyzwc3kai1puye1ykh&st=fbkgf946&dl=0>.

**Deploy model**

**Generate prediction**

**1\. Site-specific prediction**

For site-specific predictions, the sites has to be processed first using the data preprocessing steps mentioned above: _generateWindows.py_ and _getSeqOnehot.py_. Once, the one-hot encoded files are generated, those can be used with _run_DeLISeq.py_ with _predict_region_ command to predict base-level probabilities for R-loop/G4 formation. The command is as follow:

for R-loop: ```python run_DeLISeq.py predict_region -i ./RLdata/human_hg19_RL_pos_extended -m model_deliseq_xrloop/models/epoch\=5-step\=138.ckpt -cPred 2 -o ./RLdata```

for G4: ```python run_DeLISeq.py predict_region -i ./G4data/human_hg19_G4_pos_extended -m model_deliseq_xg4/models/epoch\=5-step\=138.ckpt -cPred 2 -o ./G4data```
```
# -i: path of the one-hot encoded input data
# -m: path of the saved R-loop/G4 model
# -cPred: chromosome to predict
# -o: path to model output directory
```
**2\. Chromosome-specific prediction**

2a. First, use segmentWindows.py to break chromosomes into overlapping 1,024-bp windows with a step size of 512-bp.
```
python segmentWindows.py fastapath outputpath assembly step

# fastapath: location of directory containing specific fasta sequences
# outputpath: location of output directory
# assembly: genomic assembly
# step: step size for sliding window
```
for R-loop: ```python segmentWindows.py ./hg19fasta ./RLdata hg19 512```

for G4: ```python segmentWindows.py ./hg19fasta ./G4data hg19 512```

2b. Next, use _getSeqOnehot_genome.py_ to convert DNA sequences from 1,024-bp sized windows to a five channel vector representing 'ATCGN' using one-hot encoding technique.
```
python getSeqOnehot_genome.py inputpath outputpath fastapath assembly step batchsize

# inputpath: location of input directory where outputs from step 2a are located
# outputpath: location of output directory
# fastapath: location of directory containing specific fasta sequences
# assembly: genomic assembly
# step: step size for sliding window
# batchsize: size for creating batches
```
for R-loop: ```python getSeqOnehot_genome.py ./RLdata ./RLdata ./hg19fasta hg19 512 1024```

for G4: ```python getSeqOnehot_genome.py ./G4data ./G4data ./hg19fasta hg19 512 1024```

2c. Use _run_DeLISeq.py_ with _predict_chromosome_ to predict base-level probabilities for R-loop/G4 formation for a specific chromosome. The command is as follow:

for R-loop: ```python run_DeLISeq.py predict_chromosome -i ./RLdata -o ./RLdata -sp hg19 -m model_deliseq_xrloop/models/epoch\=5-step\=138.ckpt -sl 512 -cPred 2```

for G4: ```python run_DeLISeq.py predict_chromosome -i ./G4data -o ./G4data -sp hg19 -m model_deliseq_xg4/models/epoch\=5-step\=138.ckpt -sl 512 -cPred 2```
```
# -i: path of the one-hot encoded input data
# -o: path to model output directory
# -sp: genome assembly
# -m: path of the saved R-loop/G4 model
# -sl: step size for sliding window
# -cPred: chromosome to predict
```
2d. Then, use _writeBED.py_ to merge 1,024-bp sized predictions at the corresponding chromosomal locations to obtain chromosome-wide base-level probabilities.
```
python writeBED.py inputpath bigwigpath outputpath assembly step

# inputpath: location of input directory where outputs from step 2c are located
# bigwigpath: bigWig file for experimentally observed R-loop/G4 sites data
# outputpath: location of output directory
# assembly: genomic assembly
# step: step size for sliding window
```
for R-loop: ```python writeBED.py ./RLdata ./files/human_hg19_RL_pos.bw ./RLdata hg19 512```

for G4: ```python writeBED.py ./G4data ./files/human_hg19_G4_pos.bw ./G4data hg19 512```
