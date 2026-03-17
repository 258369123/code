# coding=utf-8
"""
变量设计 采用4变量表示4分支
1 2 3 4 分支分别采用 X1 X2 X3 X4
'x1_3_3_0' 表示第3轮第一个分支的第3个nibble的第三位 最高位

"""

from gurobipy import *

import time


class MGFN:
    def __init__(self, Round, activebits):
        self.Round = Round
        self.activebits = activebits
        self.blocksize = 64
        self.filename_model = "MGFN_" + str(self.Round) + "_" + str(self.activebits) + ".lp"
        self.filename_result = "result_" + str(self.Round) + "_" + str(self.activebits) + ".txt"
        fileobj = open(self.filename_model, "w")
        fileobj.close()
        fileboj = open(self.filename_result, "w")
        fileobj.close()

    # 由论文给出S盒推出
    S_T = [[1, 1, 4, 1, -2, -2, -2, -2, 1],
           [1, 1, 1, 4, -2, -2, -2, -2, 1],
           [-2, -3, -1, -1, 6, 4, 6, 5, 0],
           [-1, 0, 0, -1, -2, -1, -1, 3, 3],
           [0, -2, -1, 0, -1, 3, -2, -1, 4],
           [1, 1, 0, 0, 1, -2, -1, -2, 2],
           [-1, 0, -2, -1, -1, 0, 2, -1, 4],
           [-1, 0, -1, 0, 0, 0, -1, 1, 2]]

    # 置换层
    Player = [4, 11, 18, 7, 23, 19, 2, 25, 14, 26, 1, 28, 20, 8, 29, 0, 31, 5, 15, 21, 9, 13, 24, 6, 17, 12, 22, 3, 16,
              30, 10, 27]

    NUMBER = 9

    def CreateObjectiveFunction(self):
        """
        创建模型变量 X1表示高16位 X4表示低16位
        """
        fileobj = open(self.filename_model, "a")
        fileobj.write("Minimize\n")
        eqn = []
        for i in range(0, 4):
            for j in range(0, 4):
                eqn.append("x1" + "_" + str(self.Round) + "_" + str(3 - j) + "_" + str(i))
        for i in range(0, 4):
            for j in range(0, 4):
                eqn.append("x2" + "_" + str(self.Round) + "_" + str(3 - j) + "_" + str(i))
        for i in range(0, 4):
            for j in range(0, 4):
                eqn.append("x3" + "_" + str(self.Round) + "_" + str(3 - j) + "_" + str(i))
        for i in range(0, 4):
            for j in range(0, 4):
                eqn.append("x4" + "_" + str(self.Round) + "_" + str(3 - j) + "_" + str(i))
        temp = " + ".join(eqn)
        fileobj.write(temp)
        fileobj.write("\n")
        fileobj.close()

    @staticmethod
    def CreateVariables(n, s):
        """
        Generate the variables used in the model.
        """
        array = [["" for i in range(0, 4)] for j in range(0, 4)]
        for i in range(0, 4):
            for j in range(0, 4):
                array[i][j] = s + "_" + str(n) + "_" + str(j) + "_" + str(i)
        return array

    def ConstraintsBySbox(self, variableu1, variableu2, variablev1, variablev2):
        fileobj = open(self.filename_model, "a")
        for k in range(0, 4):
            for coff in MGFN.S_T:
                temp = []
                for u in range(0, 4):
                    temp.append(str(coff[u]) + " " + variableu1[k][3 - u])
                for v in range(0, 4):
                    temp.append(str(coff[4 + v]) + " " + variablev1[k][3 - v])
                temp1 = " + ".join(temp)
                temp1 = temp1.replace("+ -", "- ")
                s = str(-coff[MGFN.NUMBER - 1])
                s = s.replace("--", "")
                temp1 += " >= " + s
                fileobj.write(temp1)
                fileobj.write("\n")
        for k in range(0, 4):
            for coff in MGFN.S_T:
                temp = []
                for u in range(0, 4):
                    temp.append(str(coff[u]) + " " + variableu2[k][3 - u])
                for v in range(0, 4):
                    temp.append(str(coff[4 + v]) + " " + variablev2[k][3 - v])
                temp1 = " + ".join(temp)
                temp1 = temp1.replace("+ -", "- ")
                s = str(-coff[MGFN.NUMBER - 1])
                s = s.replace("--", "")
                temp1 += " >= " + s
                fileobj.write(temp1)
                fileobj.write("\n")
        fileobj.close()

    def Constrain(self):
        """
        Generate the constraints used in the MILP model.
        """
        assert (self.Round >= 1)
        fileobj = open(self.filename_model, "a")
        fileobj.write("Subject To\n")
        fileobj.close()
        variableinx1 = MGFN.CreateVariables(0, "x1")
        variableinx2 = MGFN.CreateVariables(0, "x2")
        variableinx3 = MGFN.CreateVariables(0, "x3")
        variableinx4 = MGFN.CreateVariables(0, "x4")
        #f函数辅助变量
        variableu1 = MGFN.CreateVariables(0, "u1")
        variableu2 = MGFN.CreateVariables(0, "u2")
        variablev1 = MGFN.CreateVariables(0, "v1")
        variablev2 = MGFN.CreateVariables(0, "v2")
        variableoutx1 = MGFN.CreateVariables(1, "x1")
        variableoutx2 = MGFN.CreateVariables(1, "x2")
        variableoutx3 = MGFN.CreateVariables(1, "x3")
        variableoutx4 = MGFN.CreateVariables(1, "x4")
        if self.Round == 1:
            self.ConstraintsByCopy(variableinx1, variableu1, variableoutx3)
            self.ConstraintsByTransfer(variableinx2,variableu2)
            variableu1 = self.NibbleRotation(variableu1, 3)
            variableu2 = self.NibbleRotation(variableu2, 8)
            self.ConstraintsBySbox(variableu1, variableu2, variablev1, variablev2)
            variablev1, variablev2 = self.NibblePermutation(variablev1, variablev2)
            self.ConstraintsByXor(variableinx3, variablev1, variableoutx1)
            self.ConstraintsByXor(variableinx4, variablev2, variableoutx2)
            self.ConstraintsByTransfer(variableinx2, variableoutx4)
        else:
            self.ConstraintsByCopy(variableinx1, variableu1, variableoutx3)
            self.ConstraintsByTransfer(variableinx2, variableu2)
            variableu1 = self.NibbleRotation(variableu1, 3)
            variableu2 = self.NibbleRotation(variableu2, 8)
            self.ConstraintsBySbox(variableu1, variableu2, variablev1, variablev2)
            variablev1, variablev2 = self.NibblePermutation(variablev1, variablev2)
            self.ConstraintsByXor(variableinx3, variablev1, variableoutx1)
            self.ConstraintsByXor(variableinx4, variablev2, variableoutx2)
            self.ConstraintsByTransfer(variableinx2, variableoutx4)
            for i in range(1, self.Round):
                variableinx1 = variableoutx1
                variableinx2 = variableoutx2
                variableinx3 = variableoutx3
                variableinx4 = variableoutx4
                # f函数输出变量
                variableu1 = MGFN.CreateVariables(i, "u1")
                variableu2 = MGFN.CreateVariables(i, "u2")
                variablev1 = MGFN.CreateVariables(i, "v1")
                variablev2 = MGFN.CreateVariables(i, "v2")
                variableoutx1 = MGFN.CreateVariables((i + 1), "x1")
                variableoutx2 = MGFN.CreateVariables((i + 1), "x2")
                variableoutx3 = MGFN.CreateVariables((i + 1), "x3")
                variableoutx4 = MGFN.CreateVariables((i + 1), "x4")
                self.ConstraintsByCopy(variableinx1, variableu1, variableoutx3)
                self.ConstraintsByTransfer(variableinx2, variableu2)
                variableu1 = self.NibbleRotation(variableu1, 3)
                variableu2 = self.NibbleRotation(variableu2, 8)
                self.ConstraintsBySbox(variableu1, variableu2, variablev1, variablev2)
                variablev1, variablev2 = self.NibblePermutation(variablev1, variablev2)
                self.ConstraintsByXor(variableinx3, variablev1, variableoutx1)
                self.ConstraintsByXor(variableinx4, variablev2, variableoutx2)
                self.ConstraintsByTransfer(variableinx2, variableoutx4)
    def VariableBinary(self):
        """
        Specify the variable type.
        """
        fileobj = open(self.filename_model, "a")
        fileobj.write("Binary\n")
        for i in range(0, (self.Round + 1)):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("x1_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, (self.Round + 1)):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("x2_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, (self.Round + 1)):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("x3_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, (self.Round + 1)):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("x4_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, self.Round):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("u1_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, self.Round):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("u2_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, self.Round):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("v1_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, self.Round):
            for j in range(0, 4):
                for k in range(0, 4):
                    fileobj.write("v2_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        fileobj.write("END")
        fileobj.close()

    def Init(self):
        """
        Generate constraints introudced by the initial division property.
        """
        variableinx1 = MGFN.CreateVariables(0, "x1")
        variableinx2 = MGFN.CreateVariables(0, "x2")
        variableinx3 = MGFN.CreateVariables(0, "x3")
        variableinx4 = MGFN.CreateVariables(0, "x4")
        fileobj = open(self.filename_model, "a")
        eqn = []
        if self.activebits <= 16:
            for i in range(0, self.activebits):
                temp = variableinx4[3 - (i // 4)][i % 4] + " = 1"
                fileobj.write(temp + "\n")
            for i in range(self.activebits, 16):
                temp = variableinx4[3 - (i // 4)][i % 4] + " = 0"
                fileobj.write(temp + "\n")
            for i in range(0, 16):
                fileobj.write(variableinx1[3 - (i // 4)][i % 4] + " = 0\n")
            for i in range(0, 16):
                fileobj.write(variableinx2[3 - (i // 4)][i % 4] + " = 0\n")
            for i in range(0, 16):
                fileobj.write(variableinx3[3 - (i // 4)][i % 4] + " = 0\n")
        elif self.activebits <= 32:
            for i in range(0, 16):
                fileobj.write(variableinx4[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range(0, (self.activebits - 16)):
                fileobj.write(variableinx3[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range((self.activebits - 16), 16):
                fileobj.write(variableinx3[3 - (i // 4)][i % 4] + " = 0\n")
            for i in range(0, 16):
                fileobj.write(variableinx1[3 - (i // 4)][i % 4] + " = 0\n")
            for i in range(0, 16):
                fileobj.write(variableinx2[3 - (i // 4)][i % 4] + " = 0\n")
        elif self.activebits <= 48:
            for i in range(0, 16):
                fileobj.write(variableinx4[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range(0, 16):
                fileobj.write(variableinx3[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range(0, (self.activebits - 32)):
                fileobj.write(variableinx2[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range((self.activebits - 32), 16):
                fileobj.write(variableinx2[3 - (i // 4)][i % 4] + " = 0\n")
            for i in range(0, 16):
                fileobj.write(variableinx1[3 - (i // 4)][i % 4] + " = 0\n")
        else:
            for i in range(0, 16):
                fileobj.write(variableinx4[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range(0, 16):
                fileobj.write(variableinx3[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range(0, 16):
                fileobj.write(variableinx2[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range(0, (self.activebits - 48)):
                fileobj.write(variableinx1[3 - (i // 4)][i % 4] + " = 1\n")
            for i in range((self.activebits - 48), 16):
                fileobj.write(variableinx1[3 - (i // 4)][i % 4] + " = 0\n")
        fileobj.close()

    def MakeModel(self):
        """
        Generate the MILP model of MGFN given the round number and activebits.
        """
        self.CreateObjectiveFunction()
        self.Constrain()
        self.Init()
        self.VariableBinary()

    def WriteObjective(self, obj):
        """
        Write the objective value into filename_result.
        """
        fileobj = open(self.filename_result, "a")
        fileobj.write("The objective value = %d\n" % obj.getValue())
        eqn1 = []
        eqn2 = []
        for i in range(0, self.blocksize):
            u = obj.getVar(i)
            if u.getAttr("x") != 0:
                eqn1.append(u.getAttr('VarName'))
                eqn2.append(u.getAttr('x'))
        length = len(eqn1)
        for i in range(0, length):
            s = eqn1[i] + "=" + str(eqn2[i])
            fileobj.write(s)
            fileobj.write("\n")
        fileobj.close()

    def SolveModel(self):
        """
        Solve the MILP model to search the integral distinguisher of MGFN.
        """
        time_start = time.time()
        m = read(self.filename_model)
        counter = 0
        set_zero = []
        global_flag = False
        while counter < self.blocksize:
            m.optimize()
            # Gurobi syntax: m.Status == 2 represents the model is feasible.
            if m.Status == 2:
                obj = m.getObjective()
                if obj.getValue() > 1:
                    global_flag = True
                    break
                else:
                    fileobj = open(self.filename_result, "a")
                    fileobj.write("************************************COUNTER = %d\n" % counter)
                    fileobj.close()
                    self.WriteObjective(obj)
                    for i in range(0, self.blocksize):
                        u = obj.getVar(i)
                        temp = u.getAttr('x')
                        if temp == 1:
                            set_zero.append(u.getAttr('VarName'))
                            u.ub = 0
                            m.update()
                            counter += 1
                            break
            # Gurobi syntax: m.Status == 3 represents the model is infeasible.
            elif m.Status == 3:
                global_flag = True
                break
            else:
                print "Unknown error!"

        fileobj = open(self.filename_result, "a")
        if global_flag:
            fileobj.write("\nIntegral Distinguisher Found!\n\n")
            print "Integral Distinguisher Found!\n"
        else:
            fileobj.write("\nIntegral Distinguisher do NOT exist\n\n")
            print "Integral Distinguisher do NOT exist\n"

        fileobj.write("Those are the coordinates set to zero: \n")
        for u in set_zero:
            fileobj.write(u)
            fileobj.write("\n")
        fileobj.write("\n")
        time_end = time.time()
        fileobj.write(("Time used = " + str(time_end - time_start)))
        fileobj.close()

    def ConstraintsByCopy(self, variableinx1, variableu, variableoutx3):
        """
        1分2复制函数
        """
        fileobj = open(self.filename_model, "a")
        for i in range(0, 4):
            for j in range(0, 4):
                x_in = variableinx1[i][j]
                u = variableu[i][j]
                x3_out = variableoutx3[i][j]
                fileobj.write("{} - {} = 0\n".format(u, x_in))
                fileobj.write("{} - {} = 0\n".format(x3_out, x_in))
        fileobj.close()

    def ConstraintsByXor(self, variablein, variablev, variableout):
        """
        异或操作
        """
        fileobj = open(self.filename_model, "a")
        for i in range(0, 4):
            for j in range(0, 4):
                out = variableout[i][j]
                v = variablev[i][j]
                inp = variablein[i][j]
                fileobj.write("{} - {} - {} <= 0\n".format(out, inp, v))
                fileobj.write("{} - {} - {} <= 0\n".format(inp, out, v))
                fileobj.write("{} - {} - {} <= 0\n".format(v, inp, out))
                fileobj.write("{} + {} + {} <= 2\n".format(inp, v, out))
        fileobj.close()

    @staticmethod
    def NibbleRotation(variable, shift):
        """
        移位函数
        """
        bits = [b for row in variable for b in row]
        bits = bits[-shift:] + bits[:-shift]
        temp = [bits[i * 4:(i + 1) * 4] for i in range(4)]
        return temp


    @classmethod
    def NibblePermutation(cls, variablein1, variablein2):
        """
        P 置换函数
        """
        bits1 = [b for row in variablein1 for b in row]
        bits2 = [b for row in variablein2 for b in row]

        variable = bits1 + bits2

        temp = ["" for _ in range(32)]
        for i in range(32):
            temp[i] = variable[cls.Player[i]]

        out1_bits = temp[:16]
        out2_bits = temp[16:]

        out1 = [out1_bits[i * 4:(i + 1) * 4] for i in range(4)]
        out2 = [out2_bits[i * 4:(i + 1) * 4] for i in range(4)]

        return out1, out2

    def ConstraintsByTransfer(self, variablein, variableout):
        '''
        1分1复制
        '''
        fileobj = open(self.filename_model, "a")
        for i in range(0, 4):
            for j in range(0, 4):
                fileobj.write("{} - {} = 0\n".format(variableout[i][j], variablein[i][j]))
        fileobj.close()