from osgeo import gdal
import matplotlib.pyplot as plt
import numpy as np
import cv2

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
    NDCMI=(imgArray[x,y,2]-imgArray[x,y,0])/180
    return NDCMI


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
    return out_img
    #plt.imsave(r'C:/Users/19608/Desktop/test/3/outresult.tiff',out_img[:,:,[2,1,0]])

def LUT_uint16(src,lut,mask=None):
    """
    function:replace the pixel number of src based on lut, both src and lut are uint16
    :param src: source image
    :param lut: look up table ,store the information about the original number and the ideal number
    :return:
    """
    src = src.astype(dtype=np.uint16)
    rows,columns=src.shape
    result_image=np.zeros((rows,columns),dtype=np.uint16)
    for i in range(rows):
        for j in range(columns):
            if mask[i,j]==1:
                target_intensity=src[i,j]
                result_image[i,j]=lut[target_intensity]
    return result_image

def hist_matching(img_target,img_reference,mask1=None,mask2=None):
    """
    function:matching the two image based on histogram
    :param img_target:
    :param img_reference:
    :return:
    """
    #计算两张图像的灰度直方图，返回值为1×m矩阵，每个元素为对应区间的灰度值个数
    reference_hist=cv2.calcHist([img_reference],[0],mask2,[65536],[0,65535]) #[img]参数的值类型应为uint8或者float32, 影像的原始灰度值最高值不高于8000
    target_hist=cv2.calcHist([img_target],[0],mask1,[65536],[0,65535])


    #计算两张图像的累积分布函数CDF
    target_CDF=target_hist.cumsum()/target_hist.sum()
    reference_CDF=reference_hist.cumsum()/reference_hist.sum()

    #创建一个空的映射表，用来储存灰度级的映射关系
    mapping=np.zeros((65536,1),dtype=np.float32)

    # 对于源图像中的每个像素，找到与其灰度级别最接近的目标图像灰度级别，并进行映射
    for target_intensity in range(65536):
        source_CDF_value=target_CDF[target_intensity]
        reference_intensity=np.abs(reference_CDF-source_CDF_value).argmin()
        mapping[target_intensity]=reference_intensity

    #根据查找表函数对原影像进行灰度值变换
    img_matched=LUT_uint16(img_target,mapping,mask1)

    ros, columns = img_target.shape
    img_result=img_target[:,:].astype(dtype=np.uint16)
    for i in range(rows):
        for j in range(columns):
            if mask1[i,j]==1:
                img_result[i,j]=img_matched[i,j]

    return img_result


if __name__ == '__main__':

    ds=gdal.Open(r'C:/Users/19608/Desktop/test/3/img.dat')
    img_geotrans=(ds.GetGeoTransform())
    img_proj=(ds.GetProjection())
    band1=ds.GetRasterBand(1)
    datatype=band1.DataType
    #bands=ds.RasterCount
    imgdata=ds.ReadAsArray()
    ds=None

    #得到黑色开采区，即值为1所对应区域
    img=imgdata.transpose(1,2,0)              #转置，变为(rows,columns,bands)
    img=img.astype(dtype='float32')
    WindowSize=7
    parm1=0.001
    parm2=0.6
    parm3=0
    parm4=1
    parm5=0.001
    parm6=1.7
    out_img=findTargetZone(img,WindowSize,parm1,parm2,parm3,parm4,parm5,parm6)
    out_img=out_img.astype(dtype=np.float32)
    result = img[:, :, :]  # 用于存储结果

    #对黑色开采区进行直方图匹配
    rows,columns,bands=out_img.shape
    #构建掩膜
    for band in range(bands):
        image_target=img[:,:,band]

        mask1=out_img[:,:,band]
        mask2=np.ones((rows,columns))
        for i in range(rows):
            for j in range(columns):
                if mask1[i,j]==1:
                    mask2[i,j]=0
        mask2=mask2.astype(dtype=np.uint8)
        mask1=mask1.astype(dtype=np.uint8)
        band_sharpened=hist_matching(img_target=image_target,img_reference=image_target,mask1=mask1,mask2=mask2)
        for i in range(rows):
            for j in range(columns):
                result[i,j,band]=band_sharpened[i,j]
    result=result.astype(dtype=np.uint16)
    result=result.transpose(2,0,1)
    #cv2.imwrite(fr'C:/Users/19608/Desktop/test/4img/4result_{parm1}_{parm2}_{parm5}_{parm6}_size{WindowSize}.tif', result)
    driver = gdal.GetDriverByName("GTiff")
    newdata = driver.Create(fr'C:/Users/19608/Desktop/test/3/3result_{parm1}_{parm2}_{parm5}_{parm6}_size{WindowSize}.tiff',
                           columns,rows,bands,datatype)
    setPara(newdata,img_proj,img_geotrans)
    for bandnum in range(bands):
        newdata.GetRasterBand(bandnum+1).WriteArray(result[bandnum])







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