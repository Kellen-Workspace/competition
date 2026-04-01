from osgeo import gdal
import numpy as np
from copy import deepcopy
import cv2

def dre1(imgexpansion,x,y):
    return imgexpansion[x-2,y-2]+imgexpansion[x-1,y-1]+imgexpansion[x,y]+imgexpansion[x+1,y+1]+imgexpansion[x+2,y+2]

def dre2(imgexpansion,x,y):
    return imgexpansion[x-2,y]+imgexpansion[x-1,y]+imgexpansion[x,y]+imgexpansion[x+1,y]+imgexpansion[x+2,y]

def dre3(imgexpansion,x,y):
    return imgexpansion[x,y-2]+imgexpansion[x,y-1]+imgexpansion[x,y]+imgexpansion[x,y+1]+imgexpansion[x,y+2]

def dre4(imgexpansion,x,y):
    return imgexpansion[x-2,y+2]+imgexpansion[x-1,y+1]+imgexpansion[x,y]+imgexpansion[x+1,y-1]+imgexpansion[x+2,y-2]

def benchOptimization(imgArray,size=5):
    """
    function: to conjunct the bench and fill the hole
    :param imgArray:
    :param size: the size of window: 5
    :return:
    """
    rows, columns = imgArray.shape
    row1 = np.zeros((int((size - 1) / 2), columns + size - 1))
    row2 = np.hstack(
        (np.zeros((rows, int((size - 1) / 2))), imgArray, np.zeros((rows, int((size - 1) / 2)))))
    row3 = np.zeros((int((size - 1) / 2), columns + size - 1))
    img_expansion = np.vstack((row1, row2, row3))

    # 四个方向分别窗口计算
    array1=deepcopy(img_expansion)
    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            res=dre1(img_expansion,i,j)
            if res>3:
                array1[i,j]=1

    array2 = deepcopy(img_expansion)
    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            res = dre2(img_expansion, i, j)
            if res > 3:
                array2[i, j] = 1

    array3 = deepcopy(img_expansion)
    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            res = dre3(img_expansion, i, j)
            if res > 3:
                array3[i, j] = 1

    array4 = deepcopy(img_expansion)
    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            res = dre4(img_expansion, i, j)
            if res > 3:
                array4[i, j] = 1

    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            if array1[i,j]+array2[i,j]+array3[i,j]+array4[i,j]>0:
                img_expansion[i,j]=1

    return img_expansion

if __name__ == '__main__':
    ds=gdal.Open(r'C:/Users/19608/Desktop/j')
    imgarray=ds.ReadAsArray()
    rows,columns=imgarray.shape
    ds=None

    size=3
    result=benchOptimization(imgarray)
    cv2.imwrite(r'C:/Users/19608/Desktop/j_benchOpt_result.tif',result[int((size - 1) / 2): rows + int((size - 1) / 2),
                                                      int((size - 1) / 2): columns + int((size - 1) / 2)])
