#include <liblrn/vec3.hpp>
#include <liblrn/json-extract.hpp>

#include <boost/json/value.hpp>
#include <boost/json/object.hpp>
#include <boost/json/conversion.hpp>

namespace lrn {
Vec3 tag_invoke( boost::json::value_to_tag< Vec3 > /*unused*/, boost::json::value const& json_value ) {
    boost::json::object const& obj = json_value.as_object();
    Vec3 vec;
    extract(obj, vec.x, "x");
    extract(obj, vec.y, "y");
    extract(obj, vec.z, "z");

    return vec;
}
}