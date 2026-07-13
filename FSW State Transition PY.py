#Easier to find and edit + Gets Autofilled so made state names as constants
LAUNCH_PAD = "LAUNCH_PAD"
ASCENT = "ASCENT"
APOGEE = "APOGEE"
DESCENT = "DESCENT"
PROBE_RELEASE = "PROBE_RELEASE"
PAYLOAD_RELEASE = "PAYLOAD_RELEASE"
LANDED = "LANDED"

class State_Transition:
    #Initializing the variables
    def __init__(obj):
        obj.mode = "FLIGHT"
        obj.state = LAUNCH_PAD
        obj.ref_pressure = None
        obj.alt = 0.0
        obj.prev_alt = 0.0
        obj.peak_alt = 0.0
        obj.prev_packet_no = None
        obj.vspeed = 0.0
        obj.stable_reading = 0

    #Updating variable values per iteration
    def Var_Update(obj, packet_no, pressure):

        #1st pressure value is used for calibration into ref_pressure
        if obj.ref_pressure is None:
            obj.ref_pressure = pressure
            obj.prev_packet_no = packet_no

        obj.prev_alt = obj.alt
        obj.alt = 44330 * (1 - (pressure / obj.ref_pressure) ** 0.19026)

        #Velocity Calculation
        if packet_no - obj.prev_packet_no > 0:
            obj.vspeed = (obj.alt - obj.prev_alt) / (packet_no - obj.prev_packet_no)
        obj.prev_packet_no = packet_no

        obj.peak_alt = max(obj.peak_alt, obj.alt)

        obj.State_Update()
        return obj.state

    #Actual state transition logic
    def State_Update(obj):

        if obj.state == LAUNCH_PAD:
            if (obj.alt >= 5.0 and obj.vspeed >= 5.0):
                obj.state = ASCENT

        elif obj.state == ASCENT:
            if obj.vspeed <= 0:
                obj.state = APOGEE

        elif obj.state == APOGEE:
            obj.state = DESCENT

        elif obj.state == DESCENT:
            if obj.alt <= 0.8 * obj.peak_alt:
                obj.state = PROBE_RELEASE

        elif obj.state == PROBE_RELEASE:
            if obj.alt <= 3.0:
                obj.state = PAYLOAD_RELEASE
            else:
                obj.Failsafe(PAYLOAD_RELEASE)

        elif obj.state == PAYLOAD_RELEASE:
            if (obj.alt <= 1.0 and abs(obj.vspeed) <= 1.0):
                obj.state = LANDED
            else:
                obj.Failsafe(LANDED)

    '''
    Sample pressure values given in website end at altitude 3.1
    Isiliye failsafe dala hai to transition to next state if the altitude is less
    than 5 and vertical speed is less than 1 for 3 consecutive readings
    '''
    def Failsafe(obj, next_state):
        if (obj.alt <= 5.0 and abs(obj.vspeed) <= 1.0):
            obj.stable_reading += 1
            if obj.stable_reading >= 3:
                obj.state = next_state
                obj.stable_reading = 0
        else:
            obj.stable_reading = 0

#Sample pressure values taken from website
PRESSURE_READINGS = [
    93948, 93949, 93948, 93948, 93948, 93948, 93948, 93948, 93949, 93949, 93949, 93949, 
    93948, 93948, 93948, 93948, 93947, 93947, 93947, 93947, 93946, 93829, 93085, 92016,
    89603, 88575, 87836, 87232, 86794, 86251, 86205, 86166, 86216, 86374, 86533, 86691,
    86850, 87010, 87169, 87329, 87488, 87649, 87809, 87970, 88130, 88291, 88507, 88722,
    88938, 89154, 89371, 89589, 89806, 90024, 90243, 90462, 90681, 90901, 91121, 91342,
    91563, 91709, 91765, 91821, 91878, 91934, 91990, 92046, 92102, 92158, 92214, 92271,
    92327, 92383, 92439, 92496, 92552, 92608, 92665, 92721, 92778, 92834, 92891, 92947,
    93004, 93061, 93117, 93174, 93231, 93287, 93344, 93401, 93458, 93514, 93571, 93628,
    93685, 93742, 93799, 93856, 93913, 93913, 93913, 93913, 93913, 93912, 93913, 93913,
    93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913,
    93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913, 93913,
    93913, 93912, 93912, 93912, 93913, 93912, 93913, 93912, 93913, 93912, 93914, 93914,
    93914, 93914, 93914, 93914, 93914, 93914, 93914, 93914, 93914, 93914, 93914, 93914]

st = State_Transition()
#Displaying the output in a tabular format
print(f"{'PKT':>4}  {'PRESSURE(Pa)':>13}  {'ALT(m)':>7}      {'STATE':15}")
for packet_no in range(len(PRESSURE_READINGS)):
    pressure = PRESSURE_READINGS[packet_no]
    state = st.Var_Update(packet_no, pressure)
    print(f"{packet_no:>4}  {pressure:>9}     {st.alt:>7.1f}    {state:<15}")