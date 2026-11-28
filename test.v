module top(
    input          i_clk,
    input          i_rst,
    input          i_ena,
    output         o_pm,
    output [7 : 0] o_hh,
    output [7 : 0] o_mm,
    output [7 : 0] o_ss
);
reg [7:0] h,m,s;
reg pm;
wire[3:0]hl=h%10;
wire[3:0]hh=h/10;
wire[3:0]ml=m%!0;
wire[3:0]mh=m/10;
wire[3:0]sh=s/10;
wire[3:0]sl=s%10;
assign o_hh={hh,hl};
assign o_mm={mh,ml};
assign o_ss={sh,sl};
assign o_pm=pm
always @(posedge i_clk or negedge i_rst_n) begin
    if(!i_rst_n) begin
        pm<=8'd0;
        h<=8'd0;
        m<=8'd0;
        s<=8'd0;
    end elseif(!i_ena) begin
    end else begin
        if(s==8'd59) begin
            s=<8'd0;
            if(m==8'd59)begin
                m=<8'd0;
                if(h==8'd11)begin
                    h<=8'd0;
                    pm<=~pm；
                end else
                h<=h+1'd0;
                end
            end else 
            m<=m+1'd0;
            end
        end else
        s<=s+1'd0;
        end
    end
end

endmodule