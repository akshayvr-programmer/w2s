module skew_buffer #(
    parameter N = 4
) (
    input  wire           clk,
    input  wire           rst,
    input  wire           en,
    input  wire [N*8-1:0] in_flat,
    output wire [N*8-1:0] out_flat
);
    genvar r;
    generate
        for (r = 0; r < N; r = r + 1) begin : g_lane
            if (r == 0) begin : g_direct
                assign out_flat[7:0] = in_flat[7:0];
            end else begin : g_delay
                reg [7:0] stage [0:r-1];
                integer s;

                always @(posedge clk) begin

                    if (rst) begin
                        
                        for (s = 0; s < r; s = s  + 1) begin

                            stage[s] <= 8'd0;
                            
                        end
                    end
                    else if (en) begin 

                        stage[0] <= in_flat[r*8 +: 8];

                        for (s = 1; s < r; s =  s + 1) begin
                            
                            stage[s] <= stage[s-1];

                        end
                        

                    end

                    
                end

                assign out_flat[r*8 +: 8] = stage[r-1];
            end
        end
    endgenerate
endmodule