/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 */
/* A single-thread CPU worker with bounded binary requests. Separate process:
 * it never owns audio devices, touches engine locks or receives panel input. */
#include "tempo_model_features.h"
#include "onnxruntime_cxx_api.h"
#include <cstdint>
#include <cstdio>

static bool read_bytes(void *data,size_t count){
 return std::fread(data,1,count,stdin)==count;
}
int main(int argc,char **argv){
 if(argc!=2)return 2;
 try{
  using namespace cutglass_tempo_model;
  Ort::Env env(ORT_LOGGING_LEVEL_ERROR,"cutglass-tempo");Ort::SessionOptions options;
  options.SetIntraOpNumThreads(1);options.SetInterOpNumThreads(1);
  options.SetExecutionMode(ExecutionMode::ORT_SEQUENTIAL);
  options.AddConfigEntry("session.intra_op.allow_spinning","0");
  options.AddConfigEntry("session.inter_op.allow_spinning","0");
  Ort::Session session(env,argv[1],options);Frontend frontend;
  const char *input_names[]={"spectrogram"},*output_names[]={"beat"};
  auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
  std::array<int64_t,3> shape={1,ticks,bands};
  uint32_t ready=0x43544d31;if(std::fwrite(&ready,4,1,stdout)!=1 || std::fflush(stdout))return 3;
  uint32_t frames;
  while(read_bytes(&frames,4)){
   if(frames!=source_rate*16)return 4;
   std::vector<float> pcm((size_t)frames*2);
   if(!read_bytes(pcm.data(),pcm.size()*sizeof(float)))return 5;
   auto features=frontend(pcm.data(),frames);
   auto tensor=Ort::Value::CreateTensor<float>(memory,features.data(),features.size(),shape.data(),shape.size());
   auto output=session.Run(Ort::RunOptions{},input_names,&tensor,1,output_names,1);
   auto info=output[0].GetTensorTypeAndShapeInfo();
   if(info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT || info.GetElementCount()!=ticks)return 6;
   const float *logits=output[0].GetTensorData<float>();
   for(int i=0;i<ticks;i++)if(!std::isfinite(logits[i]))return 7;
   if(std::fwrite(logits,sizeof(float),ticks,stdout)!=ticks || std::fflush(stdout))return 8;
  }
  return std::feof(stdin)?0:9;
 }catch(const std::exception &error){std::fprintf(stderr,"Tempo worker: %s\n",error.what());return 10;}
}
