

module pe (
    input  wire               clk,
    input  wire               rst,
    input  wire               clear,
    input  wire               en,
    input  wire signed [7:0]  a_in,
    input  wire signed [7:0]  b_in,
    output reg  signed [7:0]  a_out,
    output reg  signed [7:0]  b_out,
    output wire signed [31:0] acc
);
    

    mac u_mac(.clk (clk), .rst (rst), .clear (clear), .en (en), .a (a_in), .b (b_in), .acc (acc));

    always @(posedge clk) begin
         if (rst) begin
             a_out <= 8'sd0;
             b_out <= 8'sd0;
        end else if (en) begin
            a_out <= a_in;
            b_out <= b_in;
        end
    end





endmodule

