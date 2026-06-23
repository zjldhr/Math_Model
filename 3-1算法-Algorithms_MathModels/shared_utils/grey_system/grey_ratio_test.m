function [lambda, range, pass] = grey_ratio_test(x0)
% GREY_RATIO_TEST Perform the class-ratio test for Grey System models.
%
% The class-ratio test checks whether the original data is suitable for
% Grey prediction by verifying that consecutive ratios fall within the
% admissible range [exp(-2/(n+1)), exp(2/(n+1))].
%
%   [lambda, range, pass] = grey_ratio_test(x0)
%
% Input:
%   x0     - Original data sequence (row vector)
%
% Output:
%   lambda - Class-ratio sequence: lambda(i) = x0(i) / x0(i+1)
%   range  - [min(lambda), max(lambda)]
%   pass   - true if all ratios fall in the admissible interval

    n = length(x0);
    lambda = x0(1:n-1) ./ x0(2:n);
    range = [min(lambda), max(lambda)];

    low = exp(-2 / (n + 1));
    high = exp(2 / (n + 1));
    pass = all(lambda >= low) && all(lambda <= high);
end
