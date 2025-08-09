#pragma once

#include <boost/json/value.hpp>
#include <boost/json/object.hpp>
#include <boost/json/conversion.hpp>

namespace lrn {
struct Vec3 {
    double x;
    double y;
    double z;
};

Vec3 tag_invoke( boost::json::value_to_tag< Vec3 > /*unused*/, boost::json::value const& json_value );
}
