import vsc

@vsc.randobj
class my_base_s(object):

    def __init__(self):
        self.a = vsc.rand_bit_t(8)
        self.b = vsc.rand_bit_t(8)
        self.c = vsc.rand_bit_t(8)
        self.d = vsc.rand_bit_t(8)

    @vsc.constraint
    def ab_c(self):
       self.a == self.b + self.c

    import vsc
from vsc import bin
from param_define import param_list
from dtype import dtype


class RandomCoverageHelper:
    def __init__(self):
        self.params = {}
        self.constraints = []

    def add_param(self, name, dtype, attr, value_range=None):
        """
        添加一个随机参数
        :param name: 参数名称
        :param dtype: 参数数据类型
        :param attr: 参数属性
        :param value_range: 参数的值范围（用于覆盖率统计）
        """
        # 如果 value_range 包含 range 对象，将其转换为列表
        if value_range:
            value_range = [
                list(r) if isinstance(r, range) else r
                for r in value_range
            ]
        value_range = [item for sublist in value_range for item in (sublist if isinstance(sublist, list) else [sublist])] if value_range else None
        print(f"Adding param: {name}, dtype: {dtype}, attr: {attr}, value_range: {value_range}")
        self.params[name] = {
            "type": dtype,
            "attr": list(attr),
            "value_range": value_range
        }

    def add_constraint(self, constraint_func):
        """
        添加一个约束
        :param constraint_func: 约束函数，接受参数字典作为输入
        """
        self.constraints.append(constraint_func)

    def generate_code(self):
        """
        自动生成随机化类和覆盖组
        """
        params = self.params  # 将参数传递给内部类
        constraints = self.constraints  # 将约束传递给内部类

        @vsc.randobj
        class RandomizedObject:
            def __init__(self):
                # 动态添加随机变量
                for name, param in params.items():
                    if(param["type"] == dtype.signed_int):
                        setattr(self, name, vsc.rand_int_t(param["attr"][0]))
                    elif (param["type"] == dtype.unsigned_int):
                        setattr(self, name, vsc.rand_bit_t(param["attr"][0]))
                    elif(param["type"] == dtype.enum):
                        setattr(self, name, vsc.rand_enum_t(param["attr"][0]))
                    elif (param["type"] == dtype.list):
                        setattr(self, name, vsc.rand_list_t(param["attr"][0], param["attr"][1]))
                    else:
                        raise ValueError(f"Unsupported type: {param['type']}")

            @vsc.constraint
            def constraints(self):
                # 动态添加约束
                for constraint in constraints:
                    exec(constraint)

        @vsc.covergroup
        class CoverageGroup:
            def __init__(self, obj):
                # 动态添加覆盖点
                for name, param in params.items():
                    if param["value_range"]:
                        setattr(self, name, vsc.coverpoint(
                            getattr(obj, name),
                            bins={"default": vsc.bin_array([], *param["value_range"])}
                        ))

        return RandomizedObject, CoverageGroup

# 示例用法
helper = RandomCoverageHelper()
helper.add_param("a", dtype.signed_int, [8], (100, range(0, 16)))
helper.add_param("b", dtype.signed_int, [8], (100, range(0, 16)))
helper.add_param("c", dtype.signed_int, [8], (100, range(0, 16)))
helper.add_param("d", dtype.signed_int, [8], (100, range(0, 16)))
helper.add_constraint("self.a %2 == 0")
helper.add_constraint("self.b ==self.a +1")
helper.add_constraint("self.a == 100")
RandomizedObject, CoverageGroup = helper.generate_code()

# 使用生成的类
base = RandomizedObject()
my_cg = CoverageGroup(base)

for _ in range(1):
    base.randomize()
    my_cg.sample()

print("a=%d b=%d c=%d d=%d" % (base.a, base.b, base.c, base.d))
print("==== Without Details ===")
vsc.report_coverage()
print()
print("==== With Details ===")
vsc.report_coverage(details=True)
vsc.write_coverage_db('cov.xml')
@vsc.covergroup
class my_covergroup(object):
    def __init__(self, objs):
        # self.objs = objs
        self.a = None
        for i in range(len(objs)):
            self.a = vsc.coverpoint(objs[i].a, bins={
                "a" : vsc.bin_array([], 1, 2, 4),
                "b" : vsc.bin_array([4], [8,16])
                })

objs = []
objs.append(my_base_s())
objs.append(my_base_s())
my_cg_1 = my_covergroup(objs)
for _ in range(1000):
    for base in objs:
        base.randomize()
    my_cg_1.sample()
print("a=%d b=%d c=%d d=%d" % (base.a, base.b, base.c, base.d))
print("==== Without Details ===")
vsc.report_coverage()
print()
print("==== With Details ===")
vsc.report_coverage(details=True)