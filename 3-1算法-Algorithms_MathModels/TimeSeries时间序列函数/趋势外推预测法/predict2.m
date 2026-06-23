function y = predict2(x)
    global a2 b2 K2
    y = K2*a2.^(b2.^x);
end