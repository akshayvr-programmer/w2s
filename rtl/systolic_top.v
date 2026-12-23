module systolic_top #(
    parameter N = 4
) (
    input  wire              clk,
    input  wire              rst,
    input  wire              clear,
    input  wire              en,
    input  wire [N*8-1:0]    a_cols,
    input  wire [N*8-1:0]    b_rows,
    output wire [N*N*32-1:0] c_flat
);
    wire [N*8-1:0] a_skewed;
    wire [N*8-1:0] b_skewed;

    skew_buffer #(.N(N)) u_skew_a (
        .clk      (clk),
        .rst      (rst),
        .en       (en),
        .in_flat  (a_cols),
        .out_flat (a_skewed)
    );

    skew_buffer #(.N(N)) u_skew_b (
        .clk      (clk),
        .rst      (rst),
        .en       (en),
        .in_flat  (b_rows),
        .out_flat (b_skewed)
    );


    

    

    systolic_array #(.N(N)) u_array (
        .clk (clk),
        .rst (rst),
        .clear (clear),
        .en (en),
        .a_left (a_skewed),
        .b_top (b_skewed),
        .c_flat (c_flat)

    );



   

endmodule