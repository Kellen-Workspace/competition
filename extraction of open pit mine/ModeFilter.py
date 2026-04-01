

from osgeo import gdal
import matplotlib.pyplot as plt
import numpy as np
import cv2 as cv
import statistics
from copy import deepcopy

def setPara(dataset,proj,geotrans):
    """
    function: set the proj and the geotrans
    :param dataset:
    :param proj:
    :param geotrans:
    :return:
    """
    dataset.SetGeoTransform(geotrans)
    dataset.SetProjection(proj)

def getArrayMax(imgArray):
    """
    function:get the max number of the Array
    :param imgArray:
    :return: max value
    """
    array=list(imgArray.reshape(-1,1))
    Max=max(array)
    return Max
def getMode(imgArray,Max):
    """
    function: get the mode of the Array
    :param imgArray:
    :return: mode value
    """
    Max=int(Max)
    number=[0 for value in range(Max+1)]
    rows,columns=imgArray.shape
    for i in range(rows):
        for j in range(columns):
            value_number=int(imgArray[i,j])
            number[value_number]+=1
    number=list(number)

    mode_value=max(number)
    Mode=[]
    for k in range(Max+1):
        if number[k] ==mode_value:
            Mode.append(k)
    result=sum(Mode)/len(Mode)
    return result





def window_compute(img_expansion,x,y,Size):
    """
    function: compute the mean and std of the filed image
    :param img_expansion: the image array that be expanded on the edge by fulling of zero base on the original image array
    :param x: the row-coordinate of the central point of the filed
    :param y: the column-coordinate of the central point of the filed
    :param Size: the size of the window filed,which must be an odd number.
    :return:
    """

    filed_array=img_expansion[int(x-(Size-1)/2):int(1+x+(Size-1)/2),int(y-(Size-1)/2):int(1+y+(Size-1)/2)]
    filed_img=deepcopy(filed_array)
    Max=getArrayMax(filed_img)
    Mode=getMode(filed_array,Max)
    Mode=type(filed_img[0,0])(Mode) #数值类型转换为原数据类型
    return Mode
def ModeFilter(bandArray,Windowsize):
    rows, columns = bandArray.shape
    out_Array=np.zeros((rows,columns))
    row1 = np.zeros((int((Windowsize - 1) / 2), columns + Windowsize - 1))  # zeros() param must be int
    row2 = np.hstack(
        (np.zeros((rows, int((Windowsize - 1) / 2))), bandArray, np.zeros((rows, int((Windowsize - 1) / 2)))))
    row3 = np.zeros((int((Windowsize - 1) / 2), columns + Windowsize - 1))
    img_expansion = np.vstack((row1, row2, row3))
    for i in range(int((Windowsize - 1) / 2), rows + int((Windowsize - 1) / 2)):
        for j in range(int((Windowsize - 1) / 2), columns + int((Windowsize - 1) / 2)):
            field_Mode=window_compute(img_expansion,i,j,Windowsize)
            out_Array[i - int((Windowsize - 1) / 2), j - int((Windowsize - 1) / 2)] = field_Mode

    return out_Array


if __name__ == '__main__':
    ds=gdal.Open("C:\\Users\\19608\\Desktop\\CUMT_PAPER_DATASETS\\label\\09_13.TIF")
    outpath=r'C:/Users/19608/Desktop/Gdal_result_Array_size3.tiff'

    #获取影像元数据
    band1 = ds.GetRasterBand(1)
    datatype = band1.DataType
    im_proj = (ds.GetProjection())  # 读取投影
    im_Geotrans = (ds.GetGeoTransform())  # 读取仿射变换


    bandArray=ds.ReadAsArray()
    rows,columns=bandArray.shape
    ds=None
    result_Array=ModeFilter(bandArray,3)

    #写出文件
    driver = gdal.GetDriverByName('GTiff')
    new_dataset = driver.Create(outpath , columns, rows, 1,
                                datatype)
    setPara(new_dataset, im_proj, im_Geotrans)
    new_dataset.GetRasterBand(1).WriteArray(result_Array)
    # plt.imsave(r'C:/Users/19608/Desktop/result_Array.tiff', result_Array)
    # array=np.array([[0,0,0,0,0,1,1],
    #                [0,0,0,0,1,1,1],
    #                [0,0,0,0,1,1,1],
    #                [0,0,0,0,1,1,1],[0,0,0,0,1,1,1],[0,0,0,0,1,1,1],[0,0,0,1,1,1,1],[0,0,0,1,1,1,1],[0,0,0,1,1,1,1]]
    #                )
    # result_array=ModeFilter(array,3)
    # print(result_array)
