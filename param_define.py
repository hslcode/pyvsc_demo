import copy
import vsc
from top_common import *
from dtype import dtype

param = param_attri()
constr = constraint_attri()

param.name = "aa"
param.dtype = dtype.signed_int
param.bit_width = 8
param.list_size = None
param.list_dtype = None
param.coverage = True
param.coverpoint = {"corner": vsc.bin(0, 3), "bin2": vsc.bin_array([], [4,7]), "default": vsc.bin(8), "bin4": vsc.bin(9, 10)}
param_list.append(copy.deepcopy(param))

param.name = "bb"
param.dtype = dtype.signed_int
param.bit_width = 8
param.list_size = 2
param.list_dtype = vsc.uint8_t()
param.coverage = True
param.coverpoint = {"bins": vsc.bin_array([], [0, 255])}
param_list.append(copy.deepcopy(param))

param.name = "cc"
param.dtype = dtype.unsigned_int
param.bit_width = 8
param.coverage = True
param.coverpoint = {"bins": vsc.bin_array([], [0, 255])}
param_list.append(copy.deepcopy(param))

constr.expr = "vsc.dist(self.aa, [vsc.weight(1, 10),vsc.weight(2, 20),vsc.weight(4, 40),vsc.weight((5,8), 80)])"
constraint_list.append(constr.expr)

# constr.expr = "self.bb == self.aa + 100"
# constraint_list.append(constr.expr)

constraint_list.append("self.aa in vsc.rangelist((0,10))")