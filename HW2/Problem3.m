close all;
clear;


% Problem 3
Dataset_1 = pop_loadset('filename','S02_Sess05.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

%% 
%{
Apply all four following preprocessing flows before calculating ERP at FCz:
A: Without any operation
B: Bandpass the signal (1~48 Hz)
C: Run ICA and remove bad components(Hint: using ICLabels)
D: Bandpass the signal (1~48 Hz) first and run ICA to remove bad components  
%}

A = Dataset_1;

B = pop_eegfiltnew(Dataset_1, 'locutoff',1,'hicutoff',48);

rng('default');
rng(2025, 'twister'); 


C = Dataset_1;
C = pop_runica(C, 'icatype', 'runica', 'extended',1,'rndreset','no','interrupt','on');

C = pop_iclabel(C, 'default');
pop_selectcomps(C, [1:56] );

C = pop_saveset( C, 'filename','problem3_AFTER_ICA_C.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

C = pop_loadset('filename','problem3_AFTER_ICA_C.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

C = pop_subcomp(C, [1 2 4 5 8 11 13 14 16 22 23 25 26 28 30 38 39 40 42 46 48 50 55], 0);


D = Dataset_1;
D = pop_eegfiltnew(D, 'locutoff',1,'hicutoff',48);
D = pop_runica(D, 'icatype', 'runica', 'extended',1,'rndreset','no','interrupt','on');

D = pop_iclabel(D, 'default');
pop_selectcomps(D, [1:56] );


D = pop_saveset( D, 'filename','problem3_AFTER_ICA_D.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

D = pop_loadset('filename','problem3_AFTER_ICA_D.set','filepath','C:\\Users\\percy\\OneDrive\\桌面\\大學資料\\3上\\BCI\\HW2\\data\\');

D = pop_subcomp(D, [1 6 8 10 12 14 16 17 18 19 21 23 24 26 27 31 32 33 34 37 43 44 49 51 56], 0);

all_list = [A, B, C, D];

% use peak(max)
SNR_list = [];

% use mean 
my_SNR_list = [];

method_num = length(all_list);
%% After the preprocessing, epoch the continuous EEG with a time interval [-0.2 1.3] sec, where t=0 is the feedback onset

figure;
for i=1:method_num
    current_method = all_list(i);
    current_method = pop_epoch( current_method, {'FeedBack_correct', 'FeedBack_wrong'}, [-0.2  1.3], 'newname', 'EEG_after_epoch', 'epochinfo', 'yes');


    %% Remove the epoch baseline mean
    current_method = pop_rmbase( current_method, [-200 0] ,[]);


    %% Plot the ERP at FCz time-locked to the two different events(i.e the correct and error feedback)
    % (Hint: In the MATLAB workspace, you can see an EEG structure that contains all the information of the current EEGLAB dataset. EEG.data is an array of shapes (num_channel, num_sample, num_trial))


    FCz_idx = find(strcmp({current_method.chanlocs.labels}, "FCz"));
    
    
    correct_epoch_idx = [];
    error_epoch_idx = [];

    for j = 1:length(current_method.epoch)
        if isequal(current_method.epoch(j).eventtype, 'FeedBack_correct')
            correct_epoch_idx(end+1) = j; 
        
        elseif isequal(current_method.epoch(j).eventtype, 'FeedBack_wrong')
            error_epoch_idx(end+1) = j; 
        end
    end
    
    
    correct_ERP = [];

    for j = 1:length(correct_epoch_idx)
        correct_ERP(:,:,j) = current_method.data(FCz_idx,:,correct_epoch_idx(j));
    end

    error_ERP = [];

    for j = 1:length(error_epoch_idx)
        error_ERP(:,:,j) = current_method.data(FCz_idx,:,error_epoch_idx(j));
    end
    

    correct_mean = mean(correct_ERP(:, :, :), 3);
    error_mean = mean(error_ERP(:, :, :), 3);


    times = current_method.times;

    subplot(method_num,1,i);
    
    hold on

    plot(times, correct_mean, 'DisplayName','Correct');
    plot(times, error_mean, 'DisplayName','Error');
    xlabel('Time (ms)');
    ylabel('Amplitude (µV)');

    hold off

    legend
    title('FCz ERP method', i)

    %% SNR
    pre_stim_idx = find(times >= -200 & times <= 0);
    post_stim_idx = find(times >= 0 & times <= 1000);
    
    peak_amp = max(error_mean(post_stim_idx));
    baseline_std = std(error_mean(pre_stim_idx));
    
    SNR = peak_amp / baseline_std;

    SNR_list(end+1) = SNR;

    %% MYSNR
    pre_stim_idx = find(times >= -200 & times <= 0);
    post_stim_idx = find(times >= 252 & times <= 452);
    
    peak_amp = mean(error_mean(post_stim_idx));
    baseline_std = std(error_mean(pre_stim_idx));
    
    SNR = peak_amp / baseline_std;

    my_SNR_list(end+1) = SNR;
end

disp(SNR_list);
disp(my_SNR_list);