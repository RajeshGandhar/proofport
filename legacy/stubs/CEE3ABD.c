/* Stands in for the z/OS Language Environment service CEE3ABD, which ends the
 * job step with a user abend. Here it ends the process with the abend code.
 * CBSTM03A calls it with no arguments; that is reported as code 998. */
#include <libcob.h>

int CEE3ABD(int *code) {
    int value = cob_get_num_params() > 0 ? (int)COB_BSWAP_32(*code) : 998;
    cob_stop_run(value);
    return 0;
}
