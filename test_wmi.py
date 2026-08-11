import wmi

c = wmi.WMI()
for gpu in c.Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine():
    if 'pid' in gpu.Name and int(gpu.UtilizationPercentage) > 0:
        print(f'{gpu.Name}: {gpu.UtilizationPercentage}')
