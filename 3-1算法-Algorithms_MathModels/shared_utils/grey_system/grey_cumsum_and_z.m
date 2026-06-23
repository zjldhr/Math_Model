function [x1, z] = grey_cumsum_and_z(x0)
% GREY_CUMSUM_AND_Z Compute cumulative sum and mean-generation (Z) sequence.
%
% Common preprocessing step in Grey System models (GM(1,1), GM(2,1), Verhulst).
%
%   [x1, z] = grey_cumsum_and_z(x0)
%
% Input:
%   x0  - Original data sequence (row vector)
%
% Output:
%   x1  - Cumulative sum (1-AGO) of x0
%   z   - Mean-generation sequence: z(i) = 0.5*(x1(i) + x1(i-1)), for i>=2
%          z(1) is set to 0 (unused placeholder)

    x1 = cumsum(x0);
    n = length(x0);
    z = zeros(1, n);
    for i = 2:n
        z(i) = 0.5 * (x1(i) + x1(i-1));
    end
end
