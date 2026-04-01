import numpy as np


def LUT_uint16(src,lut):
    """
    function:replace the pixel number of src based on lut, both src and lut are uint16
    :param src: source image
    :param lut: look up table ,store the information about the original number and the ideal number
    :return:
    """
    src=src.astype(dtype=np.uint16)
    rows,columns=src.shape
    result_image=np.zeros((rows,columns),dtype=np.uint16)
    for i in range(rows):
        for j in range(columns):
            target_intensity=src[i,j]
            result_image[i,j]=lut[target_intensity]
    return result_image

src=np.array([[1,1,1],[2,2,2],[0,0,0]])
lut=np.zeros((3,1))
lut[1]=10000
lut[2]=20000
lut[0]=30000
print(LUT_uint16(src,lut))


