# Shared Utilities

Common MATLAB utility functions extracted from duplicated code across the algorithms collection.
Each subdirectory contains canonical implementations that are referenced via symlinks from their original locations.

## Directory Structure

| Directory | Description | Functions |
|-----------|-------------|-----------|
| ga_operators/ | Genetic Algorithm operators (real-coded) | Cross, Mutation, Select, Code, test |
| ga_nn_operators/ | GA + Neural Network operators | Cross, Code, Decode, Mutation, Select, test, fun, draw, FIG_D, diff_u, energy, mymorlet, d_mymorlet |
| tsp_utils/ | Traveling Salesman Problem helpers | distancematrix, plotcities, fpdfprinter |
| fish_swarm/ | Artificial Fish Swarm Algorithm | AF_dist, AF_prey, AF_init, AF_swarm, AF_follow, dist |
| pso_toolbox/ | Particle Swarm Optimization toolbox | pso_Trelea_vectorized, forcerow, forcecol, goplotpso, normmat, spiral_dyn, linear_dyn |
| file_utils/ | File manipulation utilities | reshapefile |
| plot_utils/ | Plotting and visualization | dsxy2figxy, Direction_Cosine |
| grey_system/ | Grey System model utilities | grey_cumsum_and_z, grey_ratio_test, grey_gm11_predict |

## Usage

### Option 1: Run setup_paths (recommended)

In MATLAB, run `setup_paths` to add all shared utility directories to your path at once.

### Option 2: Add specific directories

Use `addpath('path/to/shared_utils/ga_operators')` to add only the subdirectory you need.

## Symlink Architecture

Original duplicate files have been replaced with relative symlinks pointing to the canonical copy in this directory. This means:
- Existing scripts continue to work without modification
- Changes to a shared utility automatically apply everywhere
- The total codebase is smaller and easier to maintain

## Grey System Utilities (New)

Extracted common patterns from the Grey prediction models:
- **grey_cumsum_and_z** - Compute cumulative sum and Z-matrix (mean generation sequence)
- **grey_ratio_test** - Class-ratio test for GM model applicability
- **grey_gm11_predict** - Complete GM(1,1) prediction pipeline
