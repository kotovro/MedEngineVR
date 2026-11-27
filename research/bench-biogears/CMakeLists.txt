cmake_minimum_required(VERSION 3.20)
project(bg_bench CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Корень установленного BioGears SDK (папка, где лежат bin/, include/, lib/).
# Задаётся при конфигурации: -DBG_SDK=D:/path/to/BG
if(NOT DEFINED BG_SDK)
  if(DEFINED ENV{BG_SDK})
    set(BG_SDK "$ENV{BG_SDK}")
  else()
    message(FATAL_ERROR "Укажите -DBG_SDK=<путь к SDK BioGears>")
  endif()
endif()

message(STATUS "BioGears SDK: ${BG_SDK}")

add_executable(bg_bench bench.cpp)

target_include_directories(bg_bench PRIVATE "${BG_SDK}/include")

target_link_libraries(bg_bench PRIVATE
  "${BG_SDK}/lib/biogears.lib"
  "${BG_SDK}/lib/biogears_cdm.lib"
  "${BG_SDK}/lib/biogears_io.lib"
  "${BG_SDK}/lib/libbiogears_common_st.lib"
)

# Рядом с exe нужны DLL движка и xerces.
add_custom_command(TARGET bg_bench POST_BUILD
  COMMAND ${CMAKE_COMMAND} -E copy_directory
          "${BG_SDK}/bin" "$<TARGET_FILE_DIR:bg_bench>"
  COMMENT "Копирую runtime BioGears рядом с bg_bench.exe")

# MSVC: движок собран с /MD, убираем несовместимые флаги отладки.
if(MSVC)
  target_compile_options(bg_bench PRIVATE /EHsc /MD /O2)
endif()
