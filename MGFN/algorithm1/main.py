# -*- coding: utf-8 -*-



from reducelin import Reduce

if __name__ == "__main__":

	cipher = "MGFN"
	# 使用MGFN的Sbox
	sbox = [0x7, 0xE, 0xF, 0x0, 0xD, 0xB, 0x8, 0x1,0x9,0x3, 0x4, 0xC, 0x2, 0x5, 0xA, 0x6]

	filename = cipher + "_Inequalities.txt"

	present = Reduce(filename, sbox)

	rine = present.InequalitySizeReduce()

	filename_result = cipher + "_Reduce_Inequalities.txt"

	fileobj = open(filename_result, "w")
	for l in rine:
		fileobj.write(str(l) + "\n")
	fileobj.close()