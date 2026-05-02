import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

class StairWearModel:
    def __init__(self):
        self.k = None
        self.b = None
        self.A = None
        self.b_exp = None
    
    def usage_wear_model(self, t, u_t, k, b):
        """实际磨损模型 m(t) = k * u(t) + b"""
        return k * u_t + b
    
    def expected_wear_model(self, t, A, b):
        """预期磨损模型 D_expected(t) = A * t^b"""
        return A * np.power(t, b)
    
    def fit_models(self, time_data, usage_data, wear_data):
        """拟合两个模型的参数"""
        # 拟合实际磨损模型
        popt_usage, _ = curve_fit(lambda t, k, b: self.usage_wear_model(t, usage_data, k, b), 
                                time_data, wear_data)
        self.k, self.b = popt_usage
        
        # 拟合预期磨损模型
        popt_expected, _ = curve_fit(self.expected_wear_model, time_data, wear_data)
        self.A, self.b_exp = popt_expected
        
        return (self.k, self.b), (self.A, self.b_exp)
    
    def calculate_error(self, measured_data, expected_data):
        """计算Error(x) = D_measured(x) - D_expected(t)"""
        return measured_data - expected_data
    
    def calculate_mse(self, measured_data, expected_data):
        """计算MSE"""
        N = len(measured_data)
        return (1/N) * np.sum((measured_data - expected_data) ** 2)

def generate_sample_data(size=50):
    """生成示例数据"""
    time_data = np.linspace(0, 10, size)
    usage_rate = np.sin(time_data) + 2  # 模拟周期性使用频率
    wear_data = 0.5 * usage_rate + 0.1 + np.random.normal(0, 0.1, size)
    return time_data, usage_rate, wear_data

def main():
    # 生成示例数据
    time_data, usage_rate, wear_data = generate_sample_data()
    
    # 创建并训练模型
    model = StairWearModel()
    (k, b), (A, b_exp) = model.fit_models(time_data, usage_rate, wear_data)
    
    # 计算预测值
    predicted_usage = model.usage_wear_model(time_data, usage_rate, k, b)
    predicted_expected = model.expected_wear_model(time_data, A, b_exp)
    
    # 计算误差
    error = model.calculate_error(wear_data, predicted_expected)
    mse = model.calculate_mse(wear_data, predicted_expected)
    
    # 输出结果
    print(f"使用频率模型参数: k={k:.3f}, b={b:.3f}")
    print(f"预期磨损模型参数: A={A:.3f}, b={b_exp:.3f}")
    print(f"MSE = {mse:.6f}")
    
   # 可视化结果
    plt.figure(figsize=(12, 8))

    # 绘制模型对比图
    plt.subplot(211)
    plt.scatter(time_data, wear_data, label='Measured Data')  # 实际测量数据点
    plt.plot(time_data, predicted_usage, 'r-', label='Usage Model')  # 使用频率模型预测线
    plt.plot(time_data, predicted_expected, 'g--', label='Expected Model')  # 预期磨损模型预测线
    plt.legend()
    plt.title('Wear Model Comparison')  # 磨损模型对比图标题

    # 绘制误差分析图
    plt.subplot(212)
    plt.plot(time_data, error, 'b-', label='Error')  # 误差曲线
    plt.axhline(y=0, color='r', linestyle='--')  # 零误差参考线
    plt.legend()
    plt.title('Error Analysis')  # 误差分析图标题

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()