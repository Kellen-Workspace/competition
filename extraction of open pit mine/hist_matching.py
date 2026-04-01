import cv2
import numpy as np
from osgeo import gdal
import matplotlib.pyplot as plt

def LUT_uint16(src,lut):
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
            target_intensity=src[i,j]
            result_image[i,j]=lut[target_intensity]
    return result_image

def hist_matching(img_target,img_reference):
    """
    function:matching the two image based on histogram
    :param imgArray1:
    :param imgArray2:
    :return:
    """
    #计算两张图像的灰度直方图，返回值为1×m矩阵，每个元素为对应区间的灰度值个数
    reference_hist=cv2.calcHist([img_reference],[0],None,[65536],[0,65535]) #[img]参数的值类型应为uint8或者float32, 影像的原始灰度值最高值不高于8000
    target_hist=cv2.calcHist([img_target],[0],None,[65536],[0,65535])
    print(reference_hist[45])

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
    img_matched=LUT_uint16(img_target,mapping)
    return img_matched




a=gdal.Open(r'C:/Users/19608/Desktop/test/1/b1.tif')
a=a.ReadAsArray()
b=gdal.Open(r'C:/Users/19608/Desktop/test/3/b1.tif')
b=b.ReadAsArray()
img1=a.astype(dtype='float32')
img2=b.astype(dtype='float32')

rows,columns=a.shape
img1_matched=hist_matching(img1,img2)

img1_matched=img1_matched.astype(dtype=np.float32)
cv2.imwrite(r'C:/Users/19608/Desktop/test/1/b1_matched.tif',img1_matched)
#plt.imsave(r'C:/Users/19608/Desktop/test/1/b1_matched.',result)


"""
mean_target =np.mean(imgArray2[0,:,:])
    std_target=np.std(imgArray2[0,:,:])
    mean_source = np.mean(imgArray1[0, :, :])
    std_source = np.std(imgArray1[0, :, :])
    vmin_target=mean_target-2*std_target
    vmax_target=mean_target+2*std_target
    vmin_source=mean_source-2*std_source
    vmax_source=mean_source+2*std_source
    clip_target = np.clip(imgArray2[0, :, :], vmin_target, vmax_target)  # clip函数将DN值映射到范围大小内
    data_target = np.array((clip_target - vmin_target) / (vmax_target - vmin_target) * 255, dtype=int)  # 需要归一化到0-255
    clip_source = np.clip(imgArray1[0,:,:],vmin_source,vmax_source)
    data_source=np.array((clip_source - vmin_source) / (vmax_source - vmin_source) * 255, dtype=int)
"""