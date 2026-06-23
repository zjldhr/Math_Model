web -broswer http://www.ilovematlab.cn/forum-221-1.html
try                                                       
    index=input('Enter subscript of element to display£º');
    disp(['a(',int2str(index),')=',num2str(a(index))])    
catch ME                                                  
    disp(['Illegal subscript£º',int2str(index)])           
    disp(['Type of error£º',ME.message])                            
end                                                       
