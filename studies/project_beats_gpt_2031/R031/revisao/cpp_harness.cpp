// Bounded local CPU replay of three cases using the recovered original model.
#include "../drenagem/gemini_original/src/degelo_drenagem_model.hpp"
#include <fstream>
#include <sstream>
#include <iostream>
#include <iomanip>
#include <string>
#include <vector>

int main(int argc,char**argv){
    if(argc!=2){std::cerr<<"usage: cpp_harness drain_cases_2048.csv\n";return 2;}
    std::ifstream f(argv[1]);if(!f){std::cerr<<"cannot open input\n";return 3;}
    std::string line;std::getline(f,line);
    std::cout<<"id,t_cavity_melt_s,t_drain_cleared_s,t_drain_choked_s,frac_cav_melted,m_collected_kg,m_retained_cav_kg,m_plug_drain_kg,m_liq_drain_kg,m_ice_cav_end_kg,min_open_frac,max_dp_kPa,t_out_final_C,t_out_peak_C,mass_residual_kg,energy_residual_rel,choked_refreeze,false_clear_hazard\n";
    int count=0;
    while(std::getline(f,line)){
        std::stringstream s(line);std::string tok;std::vector<std::string> v;
        while(std::getline(s,tok,','))v.push_back(tok);
        if(v.size()!=10)return 4;
        int id=std::stoi(v[0]);if(id!=1749&&id!=32&&id!=1560)continue;
        zpx::cedro::DrainCase c{id,std::stod(v[1]),std::stod(v[2]),std::stod(v[3]),std::stod(v[4]),std::stod(v[5]),std::stod(v[6]),std::stod(v[7]),std::stod(v[8]),std::stod(v[9])};
        auto o=zpx::cedro::eval_drain_case(c,40,.05,2400.);
        std::cout<<std::setprecision(17)<<id<<','<<o.t_cavity_melt_s<<','<<o.t_drain_cleared_s<<','<<o.t_drain_choked_s<<','<<o.frac_cav_melted_end<<','<<o.m_collected_kg<<','<<o.m_retained_cav_kg<<','<<o.m_plug_drain_kg<<','<<o.m_liq_drain_kg<<','<<o.m_ice_cav_end_kg<<','<<o.min_open_area_frac<<','<<o.max_dp_kPa<<','<<o.t_out_final_C<<','<<o.t_out_peak_C<<','<<o.mass_residual_kg<<','<<o.energy_residual_rel<<','<<o.choked_refreeze<<','<<o.false_clear_hazard<<'\n';
        ++count;
    }
    return count==3?0:5;
}
