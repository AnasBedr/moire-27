# P7-ME-042 · Rev C · Released for simulation

## 1. Frame and static model

Top view, +x right, +y up. Seat, probe and die coordinates share this origin. Horizontal distances are mm, vertical displacements µm positive up, forces N. The six vertical support cartridges act independently on a rigid carrier. Between exposures it settles quasi-statically. Ignore friction, dynamics, dead loads beyond the tabulated loads, and all other compliance.

At (x,y) the carrier plane is z = a + b x + c y. At seat i the unloaded top is t_i = h_i + shim_i + q_i. The unshimmed cold ordinate h_i is unknown. Signed shim rises are deviations from a common gauge thickness. The force on the carrier is

    F_i = k_i max(0, t_i - z(x_i,y_i)).

A separated seat carries zero. Rebalance the plane after any loss of contact. Equilibrium requires sum F = W, sum xF = Qx, sum yF = Qy. Qx and Qy are first moments of downward load, with no cross-axis swap. The same rules apply to the baseline even when it violates production limits.

## 2. Cold acceptance jig

The four runs in cold.csv use bare seats with q and shim rises set to zero. Every seat is engaged. W_N, Qx_Nmm and Qy_Nmm give total loads for those runs. P1 to P3 are independent measurements of plane height in µm at the locations in probes.csv. A to F are raw mV logged after the harness swap. Apply each channel's signed calibration in loom.csv before assigning channels to seats.

    force = (reading_mV - zero_mV) * N_per_mV

The unknown channel permutation is constant. The unique map fits all three equilibrium sums in all four runs within 1e-5 in their respective units. Average each recovered h over the four runs and round that mean to six decimal places in µm before the production analysis. Calibration loads are exempt from production limits.

## 3. Periodic production

The installed pack reads JNPKML in seat order. The installed route is 123456. For redesign use every shim in shims.csv exactly once. A route visits dies 1 to 6 once each, starts at 1 and returns to 1. The sum of min(|i-j|,6-|i-j|) over six transitions including closure cannot exceed 10. A reversed cycle is a distinct route. The closure counts toward travel and adds no seventh exposure.

Each row of states.csv is a separate indefinitely repeating run. For die d, first update the six thermal rises, then solve static equilibrium and read the optics.

    q_new[i] = decay * q_old[i] + gain * heat[d] * kernel[d,i]
    W = preload_N + W_N[d]
    Qx = x_mm[d] * W_N[d]
    Qy = y_mm[d] * W_N[d]

Here heat is the pulse magnitude in µm and kernel.csv contains dimensionless seat weights with no normalization. Preload acts at the origin. The update is per visit regardless of travel. The state before die 1 equals the state after the last die of the previous identical cycle. Use the periodic solution separately for each state. No zero reset at the seam. A release is mechanically eligible only if every reaction is in [2,100] N at all 18 exposures.

## 4. Optical datum

Use the four local corner offsets (-9,-6), (9,-6), (9,6), (-9,6) mm in that order. Rotate each by yaw_deg counterclockwise around its die center and translate it by the center in dies.csv. Optical height equals the carrier plane at that global corner plus the die's cold_bias_um. Bias affects only the optical measurement.

One focus value u in 0.25 µm increments serves all dies, corners and states. Minimize the maximum of |optical height - u| across the 72 corner readings. Any tied global optimum is acceptable. Do not adjust focus per state or use a free continuous focus.
