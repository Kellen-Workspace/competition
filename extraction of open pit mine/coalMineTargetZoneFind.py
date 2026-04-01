from osgeo import gdal
import matplotlib.pyplot as plt
import numpy as np
import cv2 as cv

def window_compute(img_expansion,x,y,Size):
    """
    function: compute the mean and std of the filed image
    :param img_expansion: the image array that be expanded on the edge by fulling of zero base on the original image array
    :param x: the row-coordinate of the central point of the filed
    :param y: the column-coordinate of the central point of the filed
    :param Size: the size of the window filed,which must be an odd number.
    :return:
    """
    filed_img=img_expansion[int(x-(Size-1)/2):int(1+x+(Size-1)/2),int(y-(Size-1)/2):int(1+y+(Size-1)/2)]
    filed_mean=np.mean(filed_img)
    filed_std=np.std(filed_img)
    return filed_mean,filed_std

def NDCMI_compute(imgArray,x,y)->float:
    """
    function:compute the NDCMI of each pixel in the img based on band1 and band3
    :param imgArray:the array of image
    :param x:the row-coordinate of the pixel
    :param y:the column-coordinate of the pixel
    :return:
    """

    #imgArray=imgArray.astype(dtype='float32')
    #imgArray[x, y, 2]=imgArray[x,y,2].astype(dtype=float)
    #imgArray[x, y, 0]=imgArray[x,y,0].astype(dtype=float)
    NDCMI=(imgArray[x,y,2]-imgArray[x,y,0])/(imgArray[x,y,2]+imgArray[x,y,0])
    return NDCMI

def hist_matching(img1Array,img2Array):
    # 计算两张图像的直方图
    hist_image1 = cv.calcHist([img1Array], [0], None, [256], [0, 256])
    hist_image2 = cv.calcHist([img2Array], [0], None, [256], [0, 256])


def findTargetZone(imgArray,Windowsize,DNparamin,DNparamax,Contrastparamin,Contrastparamax,NDCMIparamin,NDCMIparamax):
    """
    function:to find the target zone in coal mine that have both low DN number and low contrast ratio based on the\
     difference between the target zone and the entire image,what is expressly explained is that I build an index called\
      NDCMI which will be used to further ensure the precision of the final result.
    :param imgArray: the image Array to be processed
    :param Windowsize:the size of sliding window
    :param DNparamin: the min param that describes the relation of DN number between target zone and entire image
    :param DNparamax: the max param that describes the relation of DN number between target zone and entire image
    :param Contrastparamin: the min param that describes the relation of contrast ratio between target zone and entire image
    :param Contrastparamax: the max param that describes the relation of contrast ratio between target zone and entire image
    :param NDCMIparamin: the min param that be used to ascertain the target zone
    :param NDCMIparamax: the min param that be used to ascertain the target zone
    :return:
    """
    #获取波段数目
    bands=imgArray.shape[2]
    out_img=np.zeros((imgArray.shape[0],imgArray.shape[1],imgArray.shape[2]))
    for band in range(bands):
        #计算整张影像的灰度均值和标准差
        band_mean=np.mean(imgArray[:,:,band])
        band_std=np.std(imgArray[:,:,band])
        bandArray=imgArray[:,:,band]
        rows, columns = bandArray.shape
        row1 = np.zeros((int((Windowsize - 1) / 2), columns + Windowsize - 1))  # zeros() param must be int
        row2 = np.hstack((np.zeros((rows, int((Windowsize - 1) / 2))), bandArray, np.zeros((rows, int((Windowsize - 1) / 2)))))
        row3 = np.zeros((int((Windowsize - 1) / 2), columns + Windowsize - 1))
        img_expansion = np.vstack((row1, row2, row3))
        for i in range(int((Windowsize - 1) / 2),rows+int((Windowsize - 1) / 2)):
            for j in range(int((Windowsize - 1) / 2),columns+int((Windowsize - 1) / 2)):
                #compute the filed for each pixel in the original image
                filed_mean,filed_std=window_compute(img_expansion,i,j,Windowsize)
                NDCMI=NDCMI_compute(imgArray,i-int((Windowsize - 1) / 2),j-int((Windowsize - 1) / 2))
                if (filed_mean > band_mean*DNparamin and filed_mean < band_mean*DNparamax and filed_std > band_std*Contrastparamin
                    and filed_std < band_std*Contrastparamax and NDCMI > NDCMIparamin and NDCMI < NDCMIparamax):
                    out_img[i-int((Windowsize - 1) / 2),j-int((Windowsize - 1) / 2),band]=1

    #plt.imsave(r'C:/Users/19608/Desktop/test/3/outresult.tiff',out_img[:,:,[2,1,0]])
    return out_img


if __name__ == '__main__':

    ds=gdal.Open(r'C:/Users/19608/Desktop/test/3/img.dat')
    imgdata=ds.ReadAsArray()  #(bands,rows,columns)
    ds=None

    img=imgdata.transpose(1,2,0)              #转置，变为(rows,columns,bands)
    img=img.astype(dtype='float32')
    img_result=findTargetZone(img,5,0.001,0.7,0.03,0.5,0.001,1.7)
    plt.imsave(r'C:/Users/19608/Desktop/test/3/outresult.tiff', img_result)

    """
    mean=np.mean(imgdata[1,:,:])
    std=np.std(imgdata[1,:,:])
    vmin=mean-std*2
    vmax=mean+std*2
    clip=np.clip(img[:,:,[2,1,0]],vmin,vmax)   #clip函数将DN值映射到范围大小内
    a = np.array((clip-vmin)/(vmax-vmin)*255,dtype=int)  #需要归一化到0-255才能用imshow显示
    plt.imshow(a)   #(rows,columns,bands)   #加载到内存
    plt.show()    #显示图像窗口
    """