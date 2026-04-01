from osgeo import gdal
import numpy as np
from copy import deepcopy
import cv2
def Erosion(img_expansion,x,y,Size):
    filed_img = img_expansion[int(x - (Size - 1) / 2):int(x + (Size - 1) / 2),
                int(y - (Size - 1) / 2):int(y + (Size - 1) / 2)]
    s=0
    for i in range(int(x - (Size - 1) / 2),int(x + (Size - 1) / 2 +1)):
        for j in range(int(y - (Size - 1) / 2),int(y + (Size - 1) / 2 +1)):
            s+=img_expansion[i,j]

    # res=np.sum(filed_img)
    return s

def Expansion(img_expansion,x,y,Size):
    filed_img = img_expansion[int(x - (Size - 1) / 2):int(x + (Size - 1) / 2),
                int(y - (Size - 1) / 2):int(y + (Size - 1) / 2)]
    s = 0
    for i in range(int(x - (Size - 1) / 2), int(x + (Size - 1) / 2 + 1)):
        for j in range(int(y - (Size - 1) / 2), int(y + (Size - 1) / 2 + 1)):
            s += img_expansion[i, j]
    return s

def OpenCompu(imgArray,size):
    """

    :param imgArray: 2-dimension
    :return:
    """
    rows,columns=imgArray.shape
    row1=np.zeros((int((size - 1) / 2), columns + size - 1))
    row2 = np.hstack(
        (np.zeros((rows, int((size - 1) / 2))), imgArray, np.zeros((rows, int((size - 1) / 2)))))
    row3=np.zeros((int((size - 1) / 2), columns + size - 1))
    img_expansion = np.vstack((row1, row2, row3))

    #腐蚀操作
    eroresult=deepcopy(img_expansion)
    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            res=Erosion(img_expansion,i,j,size)
            if res<5:
                eroresult[i,j]=0
            else:
                eroresult[i,j]=1

    #膨胀操作
    exaresult=deepcopy(eroresult)
    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            res=Expansion(eroresult,i,j,size)
            #if eroresult[i,j]==1:
            if res >2:
                for m in range(int(i-(size-1)/2),int(i+(size-1)/2+1)):
                    for n in range(int(j-(size-1)/2),int(j+(size-1)/2+1)):
                        exaresult[m,n]=1
    return eroresult

if __name__ == '__main__':
    ds=gdal.Open(r'C:/Users/19608/Desktop/j')
    imgarray=ds.ReadAsArray()
    rows,columns=imgarray.shape
    ds=None

    size=int(input("输入窗口大小："))
    result=OpenCompu(imgarray,size)
    cv2.imwrite(r'C:/Users/19608/Desktop/j_result5.tif',result[int((size - 1) / 2): rows + int((size - 1) / 2),
                                                      int((size - 1) / 2): columns + int((size - 1) / 2)])


