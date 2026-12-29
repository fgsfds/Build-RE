; Emit all eight dispatch entries for ST(reg_index), 1 through 7.
; exchange accounts for the change in TOP after popping an operand.
form_label div_top
    fstp tbyte ptr [esp + dividend]
    exchange reg_index
    fld st(0)
    fstp tbyte ptr [esp + divisor]
    fstp tbyte ptr [esp + saved_reg]
    call fdiv_main_routine
    exchange reg_index
    fld tbyte ptr [esp + saved_reg]
    fxch st(reg_index)
    finish
form_label invalid_a
    invalid_form
form_label reverse_top
    fstp tbyte ptr [esp + divisor]
    exchange reg_index
    fstp tbyte ptr [esp + dividend]
    call fdiv_main_routine
    exchange reg_index
    fld tbyte ptr [esp + dividend]
    fxch st(reg_index)
    finish
form_label invalid_b
    invalid_form
form_label div_reg
    fxch st(reg_index)
    fstp tbyte ptr [esp + dividend]
    exchange reg_index
    fld st(0)
    fstp tbyte ptr [esp + divisor]
    fstp tbyte ptr [esp + saved_reg]
    call fdiv_main_routine
    exchange reg_index
    fld tbyte ptr [esp + saved_reg]
    finish
form_label div_pop
    fstp tbyte ptr [esp + divisor]
    exchange reg_index
    fstp tbyte ptr [esp + dividend]
    call fdiv_main_routine
    exchange reg_index
    finish
form_label reverse_reg
    fstp tbyte ptr [esp + dividend]
    exchange reg_index
    fstp tbyte ptr [esp + divisor]
    call fdiv_main_routine
    exchange reg_index
    fld tbyte ptr [esp + dividend]
    finish
form_label reverse_pop
    fstp tbyte ptr [esp + dividend]
    exchange reg_index
    fstp tbyte ptr [esp + divisor]
    call fdiv_main_routine
    exchange reg_index
    finish
