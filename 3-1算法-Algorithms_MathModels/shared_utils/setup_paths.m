function setup_paths()
% SETUP_PATHS Add shared utility directories to the MATLAB path.
%
% Run this function once per session to make all shared utilities
% available across algorithm directories.
%
% Usage:
%   setup_paths();
%
% This eliminates the need for duplicate utility files in each
% algorithm directory. The shared utilities include:
%   - ga_operators:     Genetic Algorithm operators (Cross, Mutation, Select, Code, test)
%   - ga_nn_operators:  GA operators for Neural Network optimization (Decode, draw, etc.)
%   - tsp_utils:        TSP helper functions (distancematrix, plotcities, fpdfprinter)
%   - fish_swarm:       Artificial Fish Swarm Algorithm utilities
%   - pso_toolbox:      Particle Swarm Optimization toolbox functions
%   - file_utils:       File manipulation utilities (reshapefile)
%   - plot_utils:       Plotting utilities (dsxy2figxy, Direction_Cosine)
%   - grey_system:      Grey System prediction model utilities

    base = fileparts(mfilename('fullpath'));
    subdirs = {'ga_operators', 'ga_nn_operators', 'tsp_utils', ...
               'fish_swarm', 'pso_toolbox', 'file_utils', ...
               'plot_utils', 'grey_system'};
    for i = 1:length(subdirs)
        p = fullfile(base, subdirs{i});
        if exist(p, 'dir')
            addpath(p);
        end
    end
    fprintf('Shared utility paths added successfully.\n');
end
