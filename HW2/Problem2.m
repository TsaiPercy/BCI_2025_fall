close all;
clear;



% Problem 2
Dataset_1 = pop_loadset('filename','S02_Sess05.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');


%% Plot 2D channel location map

topoplot([], Dataset_1.chanlocs, 'style', 'blank',  'electrodes', 'labelpoint', 'chaninfo', Dataset_1.chaninfo);


%% Bandpass filtering [1, 48]Hz

Dataset_1 = pop_eegfiltnew(Dataset_1, 'locutoff',1,'hicutoff',48);

%% Run ICA and record the computational time of ICA by code.

tic;
Dataset_1 = pop_runica(Dataset_1, 'icatype', 'runica', 'extended',1,'rndreset','yes','interrupt','on');
t = toc;
disp(['ICA computation time: ' num2str(t) ' seconds']);


Dataset_1 = pop_saveset( Dataset_1, 'filename','problem2_AFTER_ICA.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

Dataset_1 = pop_loadset('filename','problem2_AFTER_ICA.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

%% Plot component maps in 2D.

Dataset_1 = pop_iclabel(Dataset_1, 'default');
pop_selectcomps(Dataset_1, [1:56] );

%% Indicate noise component(s) if they exist and explain the reason why you identify this component as noise or artifact. 


Dataset_1_after = Dataset_1;

Dataset_1_after = pop_subcomp(Dataset_1_after, [1 2 3 4 7 8 10 12 15 16 19 21 22 25 26 27 30 31 33 35 37 38 40 41 42 44 45 49 50 51 53 56], 0);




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
