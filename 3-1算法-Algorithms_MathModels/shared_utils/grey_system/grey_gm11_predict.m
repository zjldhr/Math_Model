function [predict, predict_1, u] = grey_gm11_predict(x0, steps)
% GREY_GM11_PREDICT GM(1,1) Grey Model prediction.
%
% Builds and solves the GM(1,1) model using least-squares estimation.
%
%   [predict, predict_1, u] = grey_gm11_predict(x0, steps)
%
% Input:
%   x0    - Original data sequence (row vector)
%   steps - Number of steps ahead to predict (default: 0, i.e. fitted only)
%
% Output:
%   predict   - Predicted values in the original domain (restored via IAGO)
%   predict_1 - Predicted cumulative values (1-AGO domain)
%   u         - Estimated parameters [a; b]

    if nargin < 2
        steps = 0;
    end

    n = length(x0);
    [x1, z] = grey_cumsum_and_z(x0);

    B = [-z(2:n)', ones(n-1, 1)];
    Y = x0(2:n)';
    u = B \ Y;

    a = u(1);
    b = u(2);

    % Time-response sequence of the GM(1,1) model
    predict_1 = zeros(1, n + steps);
    for k = 0:(n + steps - 1)
        predict_1(k+1) = (x1(1) - b/a) * exp(-a * k) + b/a;
    end

    % Inverse accumulated generating operation (IAGO)
    predict = [predict_1(1), diff(predict_1)];
end
