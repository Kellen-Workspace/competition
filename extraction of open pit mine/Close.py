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


    #膨胀操作
    exaresult=deepcopy(img_expansion)
    for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
        for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
            res=Expansion(img_expansion,i,j,size)
            # if img_expansion[i,j]==1:
            if res>4:
                for m in range(int(i-(size-1)/2),int(i+(size-1)/2+1)):
                    for n in range(int(j-(size-1)/2),int(j+(size-1)/2+1)):
                        exaresult[m,n]=1

        # 腐蚀操作
        eroresult = deepcopy(exaresult)
        for i in range(int((size - 1) / 2), rows + int((size - 1) / 2)):
            for j in range(int((size - 1) / 2), columns + int((size - 1) / 2)):
                res = Erosion(exaresult, i, j, size)
                if res < 9:
                    eroresult[i, j] = 0
                else:
                    eroresult[i, j] = 1

    return eroresult

if __name__ == '__main__':
    ds=gdal.Open(r'C:/Users/19608/Desktop/i')
    imgarray=ds.ReadAsArray()
    ds=None


    result=OpenCompu(imgarray,3)
    cv2.imwrite(r'C:/Users/19608/Desktop/close_result19.tif',result)


