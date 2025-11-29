from collections import deque
def handlerNew(input: dict, context: object) -> dict[str, any]:
    #print(f'Context: {context.env}')

    mem_total = input.get("virtual_memory-total", 1)
    mem_buffers = input.get("virtual_memory-buffers", 0)
    mem_cached = input.get("virtual_memory-cached", 0)

    caching_percent = ((mem_buffers + mem_cached) / mem_total) * 100

    bytes_sent = input.get("net_io_counters_eth0-bytes_sent", 0)
    bytes_recv = input.get("net_io_counters_eth0-bytes_recv", 0)
    total_traffic = bytes_sent + bytes_recv

    if total_traffic > 0:
        traffic_percent = (bytes_sent / total_traffic) * 100
    else:
        traffic_percent = 0.0

    CPUs = {key: value for key, value in input.items() if 'cpu_percent-' in key}

    CPULastMinute = context.env.get("CPULastMinute", {})
    
    window_size = 12 # i used 12 here beacuse this code runs every 5 seconds
    for cpu, value in CPUs.items():
        if cpu not in CPULastMinute:
            CPULastMinute[cpu] = deque(maxlen=window_size)
        CPULastMinute[cpu].append(value)

    context.env = {
        "CPULastMinute": CPULastMinute
    }

    res = {
        "percent-memory-cache": caching_percent,
        "percent-network-egress": traffic_percent,
        "debug":"newHandler"
    }

    for cpu, value in CPULastMinute.items():
        cpu_num = cpu.split('-')[1]
        res[f"avg-util-cpu{cpu_num}-60sec"] = sum(value) / len(value) if len(value) > 0 else 0

    #print(f'Return: {res}')
    return res

