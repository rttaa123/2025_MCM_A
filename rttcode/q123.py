import pandas as pd
import numpy as np
from scipy import stats

def load_data(file_path):
    """加载并预处理数据"""
    df = pd.read_excel('data.xlsx')
    # 将像素值转换为厘米
    pixel_columns = ['D', 'W', 'S', 'L', 'R']
    df[pixel_columns] = df[pixel_columns].apply(lambda x: x * 1)
    return df

def analyze_usage_frequency(df):
    """分析使用频率
    基于深度、面积和时间的关系"""
    # 计算单位时间的磨损率
    df['wear_rate'] = df['S'] / df['T']
    
    # 根据磨损率分类使用频率
    wear_rate_mean = df['wear_rate'].mean()
    wear_rate_std = df['wear_rate'].std()
    
    frequency_categories = {
        'high': df[df['wear_rate'] > (wear_rate_mean + wear_rate_std)].index,
        'medium': df[(df['wear_rate'] >= wear_rate_mean - wear_rate_std) & 
                    (df['wear_rate'] <= wear_rate_mean + wear_rate_std)].index,
        'low': df[df['wear_rate'] < (wear_rate_mean - wear_rate_std)].index
    }
    
    return frequency_categories

def analyze_direction_preference(df):
    """分析行进方向偏好
    基于磨损的不对称性"""
    # 计算磨损的不对称性指标
    df['asymmetry'] = (df['W'] / df['R']) * (df['D'] / df['L'])
    
    # 确定方向偏好
    asymmetry_mean = df['asymmetry'].mean()
    direction_bias = "上行" if asymmetry_mean > 1 else "下行" if asymmetry_mean < 1 else "双向均衡"
    
    return direction_bias, df['asymmetry'].mean()

def analyze_concurrent_users(df):
    """分析同时使用人数
    基于宽度和最小舒适间距"""
    def calculate_max_users(row):
        available_width = row['R']  # 总可用宽度
        min_space = row['MD']  # 最小舒适间距
        person_width = row['AW']  # 单人占用宽度
        
        # 计算最大可能的并排人数
        max_users = int(available_width / (person_width + min_space))
        return max_users
    
    df['max_concurrent_users'] = df.apply(calculate_max_users, axis=1)
    
    # 根据磨损模式估计实际使用人数
    df['estimated_users'] = df.apply(
        lambda row: min(
            row['max_concurrent_users'],
            int(np.ceil((row['W'] * row['P']) / (row['AW'] * 100)))
        ),
        axis=1
    )
    
    return df['estimated_users'].mean(), df['max_concurrent_users'].mean()

def main(file_path):
    """主函数"""
    # 加载数据
    df = load_data(file_path)
    
    # 分析使用频率
    frequency_results = analyze_usage_frequency(df)
    
    # 分析方向偏好
    direction_bias, asymmetry_score = analyze_direction_preference(df)
    
    # 分析同时使用人数
    avg_users, max_users = analyze_concurrent_users(df)
    
    # 输出结果
    results = {
        "使用频率": {
            "高频率台阶数": len(frequency_results['high']),
            "中频率台阶数": len(frequency_results['medium']),
            "低频率台阶数": len(frequency_results['low'])
        },
        "方向偏好": {
            "主要方向": direction_bias,
            "不对称性得分": asymmetry_score
        },
        "使用人数": {
            "平均同时使用人数": round(avg_users, 2),
            "最大可能同时使用人数": round(max_users, 2)
        }
    }
    
    return results

if __name__ == "__main__":
    file_path = "stairs_data.xlsx"  # 替换为实际的文件路径
    results = main(file_path)
    print("\n分析结果:")
    for category, details in results.items():
        print(f"\n{category}:")
        for key, value in details.items():
            print(f"  {key}: {value}")