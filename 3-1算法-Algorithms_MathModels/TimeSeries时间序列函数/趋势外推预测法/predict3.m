function y = predict3(t)
    global a3 b3 K3
    y = 1./(K3+a3*b3.^t);
end