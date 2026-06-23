close all; clear all; clc;					%�ر�����ͼ�δ��ڣ���������ռ����б��������������
try									%��һ���ļ���Ϊgirl.bmp���ļ������ļ������ڣ����
picture=imread('girl.bmp','bmp');		%һ���ļ���Ϊgirl.jpg���ļ�
filename='girl.bmp';
catch ME
    warning('Could not read girl.bmp: %s. Trying girl.jpg instead.', ME.message)
    try
        picture=imread('girl.jpg','jpg');
        filename='girl.jpg';
    catch ME2
        error('Failed to read both girl.bmp and girl.jpg: %s', ME2.message)
    end
end
filename;
