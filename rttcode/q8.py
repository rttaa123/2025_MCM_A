import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

def determine_usage_pattern(depth_of_wear, time_period, daily_pattern):
    """
    判断使用模式是短时间大量使用还是长时间少量使用
    
    Parameters:
    depth_of_wear (float): 磨损深度
    time_period (float): 观察时间
    daily_pattern (np.array): 每日使用模式数据
    
    Returns:
    str: 使用模式类型
    dict: 详细信息
    """
    # 计算变异系数（CV）来判断使用波动
    cv = np.std(daily_pattern) / np.mean(daily_pattern)
    
    # 计算偏度来判断是否有突发性使用
    skewness = stats.skew(daily_pattern)
    
    # 计算每日平均磨损率
    daily_wear_rate = depth_of_wear / time_period
    
    pattern_info = {
        'cv': cv,
        'skewness': skewness,
        'daily_wear_rate': daily_wear_rate,
        'peak_times': None
    }
    
    # 判断标准
    if cv > 0.3 and skewness > 0.5:
        pattern = "short_term_high"
        # 找出高峰时段
        threshold = np.mean(daily_pattern) + np.std(daily_pattern)
        peak_indices = np.where(daily_pattern > threshold)[0]
        pattern_info['peak_times'] = peak_indices
    else:
        pattern = "long_term_low"
    
    return pattern, pattern_info

def estimate_usage_improved(depth_of_wear, width_of_stair, time_period, avg_person_weight, 
                          wear_per_person, location_factor=1.0, is_workday=None):
    """
    改进后的楼梯使用情况估计模型
    
    Parameters:
    depth_of_wear (float): 磨损深度 (毫米)
    width_of_stair (float): 楼梯宽度 (毫米)
    time_period (float): 观察时间段 (天)
    avg_person_weight (float): 平均每个人的重量 (千克)
    wear_per_person (float): 每人导致的磨损 (毫米/人)
    location_factor (float): 位置因子 (默认1.0)
    is_workday (list): 工作日标记列表 (可选)
    
    Returns:
    dict: 包含各种估计结果的字典
    """
    # 考虑非线性磨损
    wear_coefficient = 0.9  # 磨损系数，模拟非线性关系
    adjusted_depth = depth_of_wear ** (1/wear_coefficient)
    
    # 计算总使用人数
    total_wear_people = (adjusted_depth / wear_per_person) * location_factor
    
    # 生成工作日标记（如果未提供）
    if is_workday is None:
        is_workday = [(i % 7 < 5) for i in range(int(time_period))]
    
    # 基础日使用量
    base_daily_usage = total_wear_people / time_period

#----------------------------------------------------------------------
    # 生成每日使用模式
    daily_usage_pattern = np.zeros(int(time_period))
    #随机使用模式
    '''
    for i in range(int(time_period)):
        if is_workday[i]:
            # 工作日使用量
            daily_mean = base_daily_usage * 1.2
            daily_std = base_daily_usage * 0.2
        else:
            # 周末使用量
            daily_mean = base_daily_usage * 0.7
            daily_std = base_daily_usage * 0.15
        daily_usage_pattern[i] = np.random.normal(daily_mean, daily_std)
    '''
    #短时间大量人使用模式
    '''
    for i in range(int(time_period)):
        if i in [5, 6, 15, 16, 25, 26]:  # 指定高峰日
            # 高峰日使用量显著增加
            daily_mean = base_daily_usage * 2.5  # 增加倍数
            daily_std = base_daily_usage * 0.1
        else:
            # 普通日使用量较低
            daily_mean = base_daily_usage * 0.5
            daily_std = base_daily_usage * 0.05
        daily_usage_pattern[i] = np.random.normal(daily_mean, daily_std)
    '''
    #长时间少量人使用模式
    for i in range(int(time_period)):
        if is_workday[i]:
            # 工作日使用量稳定
            daily_mean = base_daily_usage * 1.1
            daily_std = base_daily_usage * 0.05
        else:
            # 周末使用量略低但依然稳定
            daily_mean = base_daily_usage * 0.9
            daily_std = base_daily_usage * 0.05
        daily_usage_pattern[i] = np.random.normal(daily_mean, daily_std)
#----------------------------------------------------------------------------


    # 判断使用模式
    pattern, pattern_info = determine_usage_pattern(depth_of_wear, time_period, daily_usage_pattern)
    
    # 可视化
    plt.figure(figsize=(12, 6))
    plt.plot(range(int(time_period)), daily_usage_pattern, 
             label=f"Daily Usage Pattern ({pattern})", 
             color='blue' if pattern == "long_term_low" else 'orange')
    
    if pattern == "short_term_high" and pattern_info['peak_times'] is not None:
        plt.scatter(pattern_info['peak_times'], 
                   daily_usage_pattern[pattern_info['peak_times']], 
                   color='red', label='Peak Usage Times')
    
    plt.axhline(y=np.mean(daily_usage_pattern), color='r', linestyle='--', label="Average Usage")
    plt.title(f"Estimated Stair Usage Over Time ({pattern})")
    plt.xlabel("Time (Days)")
    plt.ylabel("Usage Count")
    plt.legend()
    
    results = {
        'pattern': pattern,
        'pattern_info': pattern_info,
        'daily_usage_pattern': daily_usage_pattern,
        'average_daily_usage': int(np.mean(daily_usage_pattern)),
        'peak_usage': int(np.max(daily_usage_pattern)),
        'location_factor': location_factor
    }
    
    return results

# 示例参数
depth_of_wear = 12.0  # 磨损深度12毫米
width_of_stair = 1000.0  # 楼梯宽度1000毫米
time_period = 30.0  # 观察时间段为30天
avg_person_weight = 70.0  # 平均每个人重量为70千克
wear_per_person = 0.2  # 每人导致0.2毫米磨损
location_factor = 1.2  # 位置因子，假设是主要通道

# 运行改进后的模型
results = estimate_usage_improved(
    depth_of_wear, width_of_stair, time_period, 
    avg_person_weight, wear_per_person, location_factor
)

# 输出结果
print(f"使用模式: {'短时间大量使用' if results['pattern'] == 'short_term_high' else '长时间少量使用'}")
print(f"平均日使用人数: {results['average_daily_usage']}")
print(f"最大使用人数: {results['peak_usage']}")

if results['pattern'] == 'short_term_high' and results['pattern_info']['peak_times'] is not None:
    peak_days = results['pattern_info']['peak_times'] + 1
    print(f"高峰使用时间出现在第 {peak_days} 天")

plt.show()