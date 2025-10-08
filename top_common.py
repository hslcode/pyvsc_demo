import vsc
import json
from dtype import dtype

param_list = []
constraint_list = []

class RandomCoverageTop:
    def __init__(self,param_list, constraint_list):
        @vsc.randobj
        class RandomizedObject:
            def __init__(self):
                # 动态添加随机变量
                for param in param_list:
                    try:
                        if(param.dtype == dtype.signed_int):
                            setattr(self, param.name, vsc.rand_int_t(param.bit_width))
                        elif (param.dtype == dtype.unsigned_int):
                            setattr(self, param.name, vsc.rand_bit_t(param.bit_width))
                        elif(param.dtype == dtype.enum):
                            setattr(self, param.name, vsc.rand_enum_t(param.enum_dtype))
                        elif (param.dtype == dtype.list):
                            setattr(self, param.name, vsc.rand_list_t(param.list_dtype,param.list_size))
                        else:
                           raise ValueError(f"Unsupported type: {param.dtype}")
                    except Exception as e:
                        print(f"Error processing param {param.name}: {e}")
                        raise

            @vsc.constraint
            def constraints(self):
                # 动态添加约束
                for constraint in constraint_list:
                    exec(constraint)

        @vsc.covergroup
        class CoverageGroup:
            def __init__(self, obj):
                # 动态添加覆盖点
                for param in param_list:
                    if param.coverage == True and param.coverpoint is not None:
                        setattr(self, param.name, vsc.coverpoint(getattr(obj, param.name),
                            bins=param.coverpoint))
        
        # 将类赋值为实例属性
        self.randobj = RandomizedObject()
        self.coverobj = CoverageGroup(self.randobj)

    def dump_params(self):
        for param in param_list:
            print(f"Param Name: {param.name}, Type: {param.dtype}, Width: {param.bit_width},"
                  f" List Size: {param.list_size}, List Type: {type(param.list_dtype)}, Coverage: {param.coverage}")

    def set_params(self, params):
        # self.params = params
        pass
    
    def dump_sample(self):
        for param in param_list:
            print(f"{param.name}: {getattr(self.randobj, param.name)}")
    
    def get_val_by_name(self, name):
        return getattr(self.randobj, name)

    def save_params_to_json(self, filename):
        param_dict = {}
        for param in param_list:
            param_dict[param.name] = getattr(self.randobj, param.name)
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(param_dict, f, ensure_ascii=False, indent=4)

class param_attri():
    def __init__(self):
        self.name = None
        self.dtype = None
        self.bit_width = None
        self.enum_dtype = None
        self.list_size = None
        self.list_dtype = None
        self.coverage = True
        self.coverpoint = None
        # self.value_range = None
        
class constraint_attri():
    def __init__(self):
        self.expr = None