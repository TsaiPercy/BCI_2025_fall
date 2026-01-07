close all;
clear;



% Problem 1-1
Dataset_1 = pop_loadset('filename','S02_Sess05.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');


%% Plot 2D channel location map
figure;
topoplot([], Dataset_1.chanlocs, 'style', 'blank',  'electrodes', 'labelpoint', 'chaninfo', Dataset_1.chaninfo);


%% Run ICA and record the computational time of ICA by code.

tic;
Dataset_1 = pop_runica(Dataset_1, 'icatype', 'runica', 'extended',1,'rndreset','yes','interrupt','on');
t = toc;
disp(['ICA computation time: ' num2str(t) ' seconds']);

Dataset_1 = pop_saveset( Dataset_1, 'filename','problem1_AFTER_ICA.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

Dataset_1 = pop_loadset('filename','problem1_AFTER_ICA.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

%% Plot component maps in 2D.


Dataset_1 = pop_iclabel(Dataset_1, 'default');
pop_selectcomps(Dataset_1, [1:56] );



%% Indicate noise component(s) if they exist and explain the reason why you identify this component as noise or artifact. 


Dataset_1_after = Dataset_1;

Dataset_1_after = pop_subcomp(Dataset_1_after, [1 2 3 4 5 6 7 8 9 10 11 12 13 14 16 18 19 21 22 24 26 27 28 30 31 33 34 36 37 39 43 45 51], 0);






%% Plot the first 10-second channel data before and after deleting noise/artifact component(s).

eegplot(Dataset_1.data,                     ...
        'srate', Dataset_1.srate,           ...
        'winlength', 10,                    ...        
        'dispchans', Dataset_1.nbchan,      ... 
        'spacing', 100,                     ...            
        'eloc_file', Dataset_1.chanlocs);

eegplot(Dataset_1_after.data,                     ...
        'srate', Dataset_1_after.srate,           ...
        'winlength', 10,                    ...        
        'dispchans', Dataset_1_after.nbchan,      ... 
        'spacing', 100,                     ...            
        'eloc_file', Dataset_1_after.chanlocs);



% Problem 1-2

% eye-open
data = readtable('C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\eye-open.csv');

time = data{ 12:end , 1};
EEG_data = data{ 12:end, 3:10};
EEG_data = EEG_data';

EEG = pop_importdata(           ...
    'dataformat','array',       ...
    'data', EEG_data,           ...
    'setname','EEG_from_CSV',   ...
    'srate',1000,               ...
    'nbchan',8   ...
);

EEG = pop_chanedit(EEG, 'load','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\HW2_dataset_2_loc.ced');

pop_saveset( EEG, 'filename','Dataset_2_eye_open.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');


% eye-closed

data = readtable('C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\eye-closed.csv');

time = data{ 12:end , 1};
EEG_data = data{ 12:end, 3:10};
EEG_data = EEG_data';

EEG = pop_importdata(           ...
    'dataformat','array',       ...
    'data', EEG_data,           ...
    'setname','EEG_from_CSV',   ...
    'srate',1000,               ...
    'nbchan',8   ...
);

EEG = pop_chanedit(EEG, 'load','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\HW2_dataset_2_loc.ced');

pop_saveset( EEG, 'filename','Dataset_2_eye_closed.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');



Dataset_2_eye_open = pop_loadset('filename','Dataset_2_eye_open.set','filepath','C:\Users\percy\OneDrive\桌面\大學資料\3上\BCI\HW2\data');
Dataset_2_eye_closed = pop_loadset('filename','Dataset_2_eye_closed.set','filepath','C:\Users\percy\OneDrive\桌面\大學資料\3上\BCI\HW2\data');


choose_channel = [1,2,5,6];

%% Plot 2D channel location map 

figure;
topoplot([], Dataset_2_eye_open.chanlocs(choose_channel), 'style', 'blank',  'electrodes', 'labelpoint');

figure;
topoplot([], Dataset_2_eye_closed.chanlocs(choose_channel), 'style', 'blank',  'electrodes', 'labelpoint');

%% Plot spectra and map in 2D. 

% legend changed by manual
figure;
[spec, freqs, times, ersp] = pop_spectopo(Dataset_2_eye_open, 1, [0 Dataset_2_eye_open.pnts/Dataset_2_eye_open.srate]*1000, 'EEG' , 'freqrange',[1 40],'plotchans', [1 2 5 6],'electrodes','on');

figure;
[spec, freqs, times, ersp] = pop_spectopo(Dataset_2_eye_closed, 1, [0 Dataset_2_eye_closed.pnts/Dataset_2_eye_closed.srate]*1000, 'EEG' , 'freqrange',[1 40],'plotchans', [1 2 5 6], 'electrodes','on');


%% Plot the first 10-second channel data, and discuss anything you observed.

Dataset_2_eye_open_data_choose = Dataset_2_eye_open.data(choose_channel,:);
zscore = (Dataset_2_eye_open_data_choose - mean(Dataset_2_eye_open_data_choose,2)) ./ std(Dataset_2_eye_open_data_choose, 0, 2);

% use zscore to adjust the scale of data
eegplot(zscore,                     ...
        'srate', Dataset_2_eye_open.srate,           ...
        'winlength', 10,                    ...        
        'dispchans', length(choose_channel),      ...
        'spacing', 3, ...
        'eloc_file', Dataset_2_eye_open.chanlocs(choose_channel));

Dataset_2_eye_closed_data_choose = Dataset_2_eye_closed.data(choose_channel,:);
zscore = (Dataset_2_eye_closed_data_choose - mean(Dataset_2_eye_closed_data_choose,2)) ./ std(Dataset_2_eye_closed_data_choose, 0, 2);

% use zscore to adjust the scale of data
eegplot(zscore,                     ...
            'srate', Dataset_2_eye_closed.srate,           ...
            'winlength', 10,                    ...        
            'dispchans', length(choose_channel),      ...
            'spacing', 3, ...
            'eloc_file', Dataset_2_eye_closed.chanlocs(choose_channel));
