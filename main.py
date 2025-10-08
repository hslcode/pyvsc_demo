import vsc
import param_define
from top_common import RandomCoverageTop,param_list, constraint_list

topobj = RandomCoverageTop(param_list, constraint_list)
topobj.dump_params()
epoch = 1

for _ in range(epoch):
    topobj.randobj.randomize()
    topobj.coverobj.sample()
    topobj.dump_sample()
    topobj.save_params_to_json("params.json")
print("==== Without Details ===")
vsc.report_coverage()
print()
print("==== With Details ===")
# vsc.report_coverage(details=True)
vsc.write_coverage_db('cov.xml')

# --- TODO ---
# 1. 增加对 enum 和 list 类型的支持
# 2. 完善对约束的支持 done
# 3. 增加权重支持   done
# 4. 增加对step的支持
# 5. 增加输出json的功能 done
# 6. 增加公共路径下批量json保存的功能 