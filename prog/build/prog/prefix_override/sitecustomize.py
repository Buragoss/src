import sys
if sys.prefix == '/opt/homebrew/Caskroom/miniconda/base/envs/ros_humble':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/Users/vyacheslav/ros2_ws/src/prog/install/prog'
