import numpy as np
import matplotlib.pyplot as plt

def estimate_usage(depth_of_wear, width_of_stair, time_period, avg_person_weight, wear_per_person, peak_usage_factor=1.5):
    """
    估计典型一天内的使用人数，优化考虑了高峰使用量。

    Parameters:
    depth_of_wear (float): 磨损深度 (毫米)
    width_of_stair (float): 楼梯宽度 (毫米)
    time_period (float): 观察时间段 (天)
    avg_person_weight (float): 平均每个人的重量 (千克)
    wear_per_person (float): 每人导致的磨损 (毫米/人)
    peak_usage_factor (float): 高峰时段的使用倍增因子（默认为1.5）

    Returns:
    int: 估计的日使用人数
    """
    
    # 计算在指定时间段内的总磨损人数
    total_wear_people = depth_of_wear / wear_per_person
    
    # 假设时间段内的使用模式呈正态分布
    daily_usage = total_wear_people / time_period
    
    # 考虑高峰使用情况（使用时间内的高峰期使用量）
    peak_usage = daily_usage * peak_usage_factor

    # **去掉突发使用因子或设置其为1**，以模拟长时间少量人使用的情况
    burst_usage_factor = 1.0  # 将突发使用因子设置为1，避免突发波动
    burst_usage = daily_usage * burst_usage_factor  # 这里可以保持平稳

    # 可视化每日使用人数变化（假设使用正态分布进行建模）
    daily_usage_pattern = np.random.normal(daily_usage, daily_usage * 0.05, int(time_period))  # 缩小波动幅度，模拟较平稳使用

    # 画出每日的使用人数变化
    plt.plot(range(int(time_period)), daily_usage_pattern, label="Daily Usage Pattern")
    plt.axhline(y=peak_usage, color='r', linestyle='--', label="Peak Usage Estimate")
    plt.axhline(y=burst_usage, color='g', linestyle='--', label="Burst Usage Estimate")
    plt.title("Estimated Stair Usage Over Time (Low Usage Scenario)")
    plt.xlabel("Time (Days)")
    plt.ylabel("Usage Count")
    plt.legend()
    plt.show()
    
    return int(daily_usage), int(peak_usage), int(burst_usage)

# 示例参数
depth_of_wear = 12.0  # 磨损深度12毫米
width_of_stair = 1000.0  # 楼梯宽度1000毫米
time_period = 30.0  # 观察时间段为30天
avg_person_weight = 70.0  # 平均每个人重量为70千克
wear_per_person = 0.2  # 每人导致0.2毫米磨损
peak_usage_factor = 1.5  # 假设高峰时段的使用量为平时的1.5倍

# 调用估算函数
estimated_daily_usage, estimated_peak_usage, estimated_burst_usage = estimate_usage(depth_of_wear, width_of_stair, time_period, avg_person_weight, wear_per_person, peak_usage_factor)

# 输出估算结果
print(f"估计的典型一天内使用人数: {estimated_daily_usage}")
print(f"高峰时段的估计使用人数: {estimated_peak_usage}")
print(f"短时间内大量使用时估计的使用人数: {estimated_burst_usage}")
