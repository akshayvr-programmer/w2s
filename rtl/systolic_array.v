module systolic_array #(
    parameter N = 4
) (
    input  wire                clk,
    input  wire                rst,
    input  wire                clear,
    input  wire                en,
    input  wire [N*8-1:0]      a_left,
    input  wire [N*8-1:0]      b_top,
    output wire [N*N*32-1:0]   c_flat
);
    
    wire signed [7:0] a_wire [0:N-1][0:N];

    
    
    wire signed [7:0] b_wire [0:N][0:N-1];

    genvar i, j;
    generate
        
        for (i = 0; i < N; i = i+1) begin : g_edge
            assign a_wire[i][0] = a_left[i*8 +: 8];
            assign b_wire[0][i] = b_top[i*8 +: 8];
        end

        for (i = 0; i < N; i = i + 1) begin : g_row
            for (j = 0; j < N; j = j + 1) begin : g_col

                pe u_pe (.clk (clk), .rst (rst), .clear (clear), .en (en), .a_in (a_wire[i][j]), .a_out (a_wire[i][j+1]), .b_in (b_wire[i][j]), .b_out (b_wire[i+1][j]), .acc (c_flat[(i*N + j)*32 +: 32]));



                
                

            end
        end



    endgenerate
endmodule
