"""Initialize only newly launched CARLA processes."""
from world_setup import prepare,connect
import sys
town=sys.argv[1]
assert town in ('Town04','Town03','Town05','Town10HD_Opt')
prepare(connect(),town,101,False)
