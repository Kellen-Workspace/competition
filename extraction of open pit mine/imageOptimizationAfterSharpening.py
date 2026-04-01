from osgeo import gdal
import numpy as np
import cv2

#导入图像
ds=gdal.Open(r'C:/Users/19608/Desktop/test/opt4_result_0.001_0.65_0_0.23_size7.tif')
img=ds.ReadAsArray()
ds=None

#调整维度
img=img.transpose(1,2,0)
rows,columns,bands=img.shape
print(img.shape)
for band in range(bands):
    for i in range(rows):
        for j in range(columns):
            value_list=[img[i,j,number] for number in range(bands) if img[i,j,number]>2*img[i,j,band]]
            if value_list:
                img[i,j,band]=sum(value_list)/len(value_list)

cv2.imwrite(r'C:/Users/19608/Desktop/test/absopt4_result_0.001_0.65_0_0.23_size7.tif',img)
