# -*- coding: utf-8 -*-

"""
左分支使用 l 表示  右分支使用 r 表示
"""
from gurobipy import *

import time


class GOST:
    def __init__(self, Round, activebits):
        self.Round = Round
        self.activebits = activebits  # 活跃比特因子
        self.blocksize = 64
        self.filename_model = "GOST_" + str(self.Round) + "_" + str(self.activebits) + ".lp"
        self.filename_result = "result_" + str(self.Round) + "_" + str(self.activebits) + ".txt"
        fileobj = open(self.filename_model, "w")
        fileobj.close()
        fileboj = open(self.filename_result, "w")
        fileobj.close()

    # Linear inequalities for the 8 Sboxes used in GOST round function
    # 由s盒生成的不等式
    S_T = [[[1, 1, 4, 1, -2, -2, -2, -2, 1],
            [0, 0, 0, 3, -1, -1, -1, -1, 1],
            [-3, 0, -3, -3, -1, 2, -1, 2, 7],
            [3, 0, 0, 0, -1, -1, -1, -1, 1],
            [-1, -1, 0, -1, 3, 2, 3, 2, 0],
            [-1, 0, -1, 0, -2, -1, 3, -1, 3],
            [-1, 0, -1, -1, 3, -1, -2, -1, 4],
            [0, 0, -1, 0, 1, 1, 1, 1, 0]],
            #s1
           [[1, 1, 1, 4, -2, -2, -2, -2, 1],
            [0, 0, 3, 0, -1, -1, -1, -1, 1],
            [-3, -4, -8, -5, -2, 1, 4, 3, 14],
            [2, 0, 0, 0, 0, -1, -1, -1, 1],
            [-1, 0, -2, -1, 2, 3, 3, 3, 0],
            [-4, -2, -4, -2, 2, 1, -1, 1, 9],
            [0, 0, 0, 0, -1, 1, 0, -1, 1],
            [-2, 0, -1, -2, 1, 1, 1, 0, 3],
            [1, 2, 1, 1, -2, -1, -2, -1, 1],
            [0, 0, 0, 2, 0, -1, -1, -1, 1],
            [-1, 0, -2, -2, 1, 1, 2, 2, 2],
            [-1, -1, -1, 0, 2, 3, 2, 3, 0]],

           [[1, 1, 4, 1, -2, -2, -2, -2, 1],
            [-1, -1, -3, -1, 7, -2, -4, -2, 7],
            [0, 0, 0, 0, -1, -1, -1, 2, 1],
            [-1, -1, 0, -1, 3, 2, 3, 2, 0],
            [0, 0, 0, 0, -1, 0, 1, -1, 1],
            [0, 0, 0, 0, -1, 2, -1, -1, 1],
            [-1, -1, -2, 0, 3, 4, 2, 4, 0],
            [0, -1, 0, -1, 2, 2, 2, 1, 0],
            [1, 1, 1, 1, -1, -1, -1, -1, 0]],

           [[4, 1, 1, 1, -2, -2, -2, -2, 1],
            [0, 3, 0, 0, -1, -1, -1, -1, 1],
            [-1, -1, -2, -2, 4, 5, 5, 5, 0],
            [0, 0, 0, 3, -1, -1, -1, -1, 1],
            [-3, 0, 0, -3, 1, 1, -2, 1, 5],
            [-1, 0, 0, 0, -1, -1, 2, -1, 2],
            [0, 0, 0, 0, 2, -1, -1, -1, 1],
            [2, 0, 0, 0, -1, 0, -1, -1, 1],
            [0, -1, -1, -1, 2, 2, 3, 3, 0]],

           [[1, 1, 1, 1, -1, -1, -1, -1, 0],
            [-1, -1, -1, 0, -2, 4, -1, -2, 4],
            [-2, -1, 0, -1, 1, 1, 2, 3, 1],
            [0, -1, 0, 0, 2, -1, -1, -1, 2],
            [3, 0, 0, 0, -1, -1, -1, -1, 1],
            [-1, 2, -1, 2, -2, -1, -1, -1, 3],
            [-1, -1, -1, -1, 3, 3, 3, 3, 0],
            [-2, -1, 0, -1, 1, -2, 1, 0, 4],
            [-2, -1, 0, -2, 1, 1, -2, 0, 5],
            [-2, -1, -1, -2, 0, 1, 0, 1, 4]],

           [[1, 1, 1, 1, -1, -1, -1, -1, 0],
            [0, 0, 0, 0, -1, 2, -1, -1, 1],
            [0, 0, 0, 0, 2, -1, -1, -1, 1],
            [-2, -1, -1, -2, 5, 4, 5, 5, 0],
            [0, 0, 0, 0, -1, -1, -1, 2, 1],
            [-3, -3, 0, 0, -2, 1, 1, 1, 5],
            [0, 0, 0, 0, -1, -1, 2, -1, 1],
            [0, -1, -1, -1, 3, 3, 3, 2, 0]],

           [[1, 1, 1, 4, -2, -2, -2, -2, 1],
            [3, 0, 0, 0, -1, -1, -1, -1, 1],
            [-2, 0, -1, -1, 0, 1, -1, 1, 3],
            [0, 0, 0, 0, -1, -1, 2, -1, 1],
            [-2, -2, -1, -1, 5, 5, 4, 4, 0],
            [0, 1, 2, 0, -1, -1, -1, -1, 1],
            [0, -1, -2, -1, 3, -2, -1, -1, 5],
            [-2, -5, -3, -5, 1, -1, 2, 2, 11],
            [-1, -1, 0, 0, 1, 1, 1, 0, 1]],

           [[1, 1, 1, 1, -1, -1, -1, -1, 0],
            [0, 0, 0, 0, -1, 2, -1, -1, 1],
            [0, 0, 0, 0, -1, -1, 2, -1, 1],
            [-2, -1, -2, -1, 4, 5, 4, 5, 0],
            [0, 0, 0, 0, 2, -1, -1, -1, 1],
            [0, 0, 0, 0, -1, -1, -1, 2, 1],
            [-1, -2, -1, -2, 5, 5, 5, 4, 0]]]

    # Sbox permutation
    Player = [1, 3, 0, 2, 5, 7, 4, 6]

    NUMBER = 9

    def CreateObjectiveFunction(self):
        """
        目标函数创建
        左分支使用L 右分支使用R
        Create objective function of the MILP model.
        """
        fileobj = open(self.filename_model, "a")
        fileobj.write("Minimize\n")
        eqn = []
        for i in range(0, 8):
            for j in range(0, 4):
                eqn.append("l" + "_" + str(self.Round) + "_" + str(3 - j) + "_" + str(i))
        for i in range(0, 8):
            for j in range(0, 4):
                eqn.append("r" + "_" + str(self.Round) + "_" + str(3 - j) + "_" + str(i))
        temp = " + ".join(eqn)
        fileobj.write(temp)
        fileobj.write("\n")
        fileobj.close()

    @staticmethod
    def CreateVariables(n, s):
        """
        批量生成模型的变量名
        Generate the variables used in the model.

        """
        #生成一个4x8的数组
        array = [["" for i in range(0, 4)] for j in range(0, 8)]
        for i in range(0, 8):
            for j in range(0, 4):
                array[i][j] = s + "_" + str(n) + "_" + str(j) + "_" + str(i)
                #插入每个变量的状态
        return array

    def ConstraintsBySbox(self, variable1, variable2):
        """
        S盒
        Generate the constraints by Sbox layer.
        """
        fileobj = open(self.filename_model, "a")
        for k in range(0, 8):
            for coff in GOST.S_T[7 - k]:
                temp = []
                for u in range(0, 4):
                    temp.append(str(coff[u]) + " " + variable1[k][3 - u])
                for v in range(0, 4):
                    temp.append(str(coff[4 + v]) + " " + variable2[k][3 - v])
                temp1 = " + ".join(temp)
                temp1 = temp1.replace("+ -", "- ")
                s = str(-coff[GOST.NUMBER - 1])
                s = s.replace("--", "")
                temp1 += " >= " + s
                fileobj.write(temp1)
                fileobj.write("\n")
        fileobj.close();

    def ConstraintsByCopy(self, variabler, variableu, variablel):
        """
        将右分支复制成两份  加上约束条件 f(r,u,l) ==> r - u -l = 0
        Generate the constraints by copy operation.
        """
        fileobj = open(self.filename_model, "a")
        for i in range(0, 8):
            for j in range(0, 4):
                temp = []
                temp.append(variabler[i][j])
                temp.append(variableu[i][j])
                temp.append(variablel[i][j])
                s = " - ".join(temp)
                s += " = 0"
                fileobj.write(s)
                fileobj.write("\n")
        fileobj.close()

    def ConstraintsByXor(self, variablel, variableinv, variabler):
        """
        XOR运算
        Generate the constraints by Xor operation.
        """
        fileobj = open(self.filename_model, "a")
        for i in range(0, 8):
            for j in range(0, 4):
                temp = []
                temp.append(variablel[i][j])
                temp.append(variableinv[i][j])
                temp.append(variabler[i][j])
                '''
                s = " - ".join(temp)
                s += " = 0"
                修改成GOST的约束条件
                '''
                s = "{} + {} - {} = 0".format(variablel[i][j], variableinv[i][j], variabler[i][j])
                fileobj.write(s)
                fileobj.write("\n")
        fileobj.close()

    @classmethod
    def NibblePermutation(cls, variable):
        '''
        未使用的函数
        Permute the nibble.
        '''
        temp = [["" for i in range(0, 4)] for j in range(0, 8)]
        for i in range(0, 8):
            temp[i] = variable[cls.Player[i]]
        return temp

    @staticmethod
    def NibbleRotation(variable):
        """
        原本LBlock算法的左移
        每个字节左移两位
        Rotate the nibble.
        temp = [["" for i in range(0, 4)] for j in range(0, 8)]
        for i in range(0, 8):
            temp[i] = variable[(i + 2) % 8]
        return temp
        """
        """
            GOST算法的左移11位
            把 8x4 的矩阵按 bit 展开成一维，左移 11 位，再还原成 8x4
        """
        bits = [b for row in variable for b in row]
        shift = 11
        bits = bits[shift:] + bits[:shift]
        temp = [bits[i * 4:(i + 1) * 4] for i in range(8)]
        return temp

    def Constraint(self):
        """
        算法控制器
        Generate the constraints used in the MILP model.
        """
        assert (self.Round >= 1)
        fileobj = open(self.filename_model, "a")
        fileobj.write("Subject To\n")
        fileobj.close()
        #初始化变量状态
        #
        variableinl = GOST.CreateVariables(0, "l")
        variableinr = GOST.CreateVariables(0, "r")
        variableu = GOST.CreateVariables(0, "u")
        variablev = GOST.CreateVariables(0, "v")
        variableoutl = GOST.CreateVariables(1, "l")
        variableoutr = GOST.CreateVariables(1, "r")
        if self.Round == 1:
            #第一轮右分支复制 输入R 输出U和L
            self.ConstraintsByCopy(variableinr, variableu, variableoutl)
            #S盒运算
            self.ConstraintsBySbox(variableu, variablev)
            #LBlock算法的v重排 这里应该不需要
            '''
            不需要 后面删除
            variablev = GOST.NibblePermutation(variablev)
            '''
            #对S盒输出的V进行左移11位
            variableinv = GOST.NibbleRotation(variablev)
            #进行XOR
            self.ConstraintsByXor(variableinl, variableinv, variableoutr)
        else:
            self.ConstraintsByCopy(variableinr, variableu, variableoutl)
            self.ConstraintsBySbox(variableu, variablev)
            '''
            不需要 后面删除
            variablev = GOST.NibblePermutation(variablev)
            '''
            variableinv = GOST.NibbleRotation(variablev)
            self.ConstraintsByXor(variableinl, variableinv, variableoutr)
            for i in range(1, self.Round):
                #每一轮结束后的状态更新
                variableinl = variableoutl
                variableinr = variableoutr
                variableoutr = GOST.CreateVariables((i + 1), "r")
                variableoutl = GOST.CreateVariables((i + 1), "l")
                variableu = GOST.CreateVariables(i, "u")
                variablev = GOST.CreateVariables(i, "v")
                self.ConstraintsByCopy(variableinr, variableu, variableoutl)
                self.ConstraintsBySbox(variableu, variablev)
                #不需要置换S盒
                '''
                variablev = GOST.NibblePermutation(variablev)
                '''
                variableinv = GOST.NibbleRotation(variablev)
                self.ConstraintsByXor(variableinl, variableinv, variableoutr)

    def VariableBinary(self):
        """
        Specify the variable type.
        """
        fileobj = open(self.filename_model, "a")
        fileobj.write("Binary\n")
        for i in range(0, (self.Round + 1)):
            for j in range(0, 8):
                for k in range(0, 4):
                    fileobj.write("l_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, (self.Round + 1)):
            for j in range(0, 8):
                for k in range(0, 4):
                    fileobj.write("r_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, self.Round):
            for j in range(0, 8):
                for k in range(0, 4):
                    fileobj.write("u_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        for i in range(0, self.Round):
            for j in range(0, 8):
                for k in range(0, 4):
                    fileobj.write("v_" + str(i) + "_" + str(k) + "_" + str(j))
                    fileobj.write("\n")
        fileobj.write("END")
        fileobj.close()

    def Init(self):
        """
        根据输入的activae来 活化 比特 因子
        Generate the initial constraints introduced by the initial division property.
        """
        variabler = GOST.CreateVariables(0, "r")
        variablel = GOST.CreateVariables(0, "l")
        fileobj = open(self.filename_model, "a")
        eqn = []
        if self.activebits <= 32:
            for i in range(0, self.activebits):
                temp = variabler[7 - (i / 4)][i % 4] + " = 1"
                fileobj.write(temp)
                fileobj.write("\n")
            for i in range(self.activebits, 32):
                temp = variabler[7 - (i / 4)][i % 4] + " = 0"
                fileobj.write(temp)
                fileobj.write("\n")
            for i in range(0, 32):
                temp = variablel[7 - (i / 4)][i % 4] + " = 0"
                fileobj.write(temp)
                fileobj.write("\n")

        else:
            for i in range(0, 32):
                temp = variabler[7 - (i / 4)][i % 4] + " = 1"
                fileobj.write(temp)
                fileobj.write("\n")
            for i in range(0, (self.activebits - 32)):
                temp = variablel[7 - (i / 4)][i % 4] + " = 1"
                fileobj.write(temp)
                fileobj.write("\n")
            for i in range((self.activebits - 32), 32):
                temp = variablel[7 - (i / 4)][i % 4] + " = 0"
                fileobj.write(temp)
                fileobj.write("\n")
        fileobj.close()

    def MakeModel(self):
        """
        初始化模型
        Generate the MILP model of LBock given the round number and activebits.
        """
        self.CreateObjectiveFunction()
        self.Constraint()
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
        求解模型
        Solve the MILP model to search the integral distinguisher of GOST.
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
