from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from collections import defaultdict
from .serializers import CeilingEstimateSerializer, LocationInputSerializer
from .services import predict_cost_multiplier, get_feature_importance
# from .city import get_city_data  # city.py was deleted by user, using defaults instead

class LocationAIView(APIView):
    def post(self, request):
        serializer = LocationInputSerializer(data=request.data)
        if serializer.is_valid():
            state = serializer.validated_data['state']
            city = serializer.validated_data['city']

            # city.py was deleted, using "metro" as default city type
            multiplier = predict_cost_multiplier(
                state=state,
                city_type="metro"
            )

            importance = get_feature_importance()

            return Response({
                "message": "Location data processed successfully",
                "state": state,
                "city": city,
                "city_type_detected": "metro", # Defaulting to metro since city.py was deleted
                "multiplier": round(multiplier, 2),
                "insights": importance
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ListEstimatesAPI(APIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        if not user_id:
            return Response({"error": "User ID required"}, status=status.HTTP_400_BAD_REQUEST)
        
        from .models import CeilingEstimate
        estimates = CeilingEstimate.objects.filter(user_id=user_id).order_by('-id')
        
        # Group estimates by customer_name (project name)
        grouped_data = defaultdict(lambda: {
            "customer_name": "",
            "overall_grand_total": 0.0,
            "ai_multiplier_applied": 1.0,
            "package_name": "Premium", 
            "rooms_dict": defaultdict(lambda: {"room_name": "", "room_total_cost": 0.0, "items": []}),
            "id": 0 
        })
        
        for e in estimates:
            project = grouped_data[e.customer_name]
            project["customer_name"] = e.customer_name
            project["overall_grand_total"] += float(e.total_cost)
            project["ai_multiplier_applied"] = e.multiplier 
            if e.package:
                project["package_name"] = e.package.name
                
            room = project["rooms_dict"][e.work_type]
            room["room_name"] = e.work_type
            room["room_total_cost"] += float(e.total_cost)
            room["items"].append({
                "work_name": e.work_type,
                "item_cost": float(e.total_cost)
            })
            
            if project["id"] == 0:
                project["id"] = e.id

        # Convert rooms_dict to list
        final_list = []
        for p_name, p_data in grouped_data.items():
            final_list.append({
                "id": p_data["id"],
                "customer_name": p_data["customer_name"],
                "overall_grand_total": round(p_data["overall_grand_total"], 2),
                "ai_multiplier_applied": p_data["ai_multiplier_applied"],
                "package_name": p_data["package_name"],
                "rooms": list(p_data["rooms_dict"].values())
            })

        return Response(final_list, status=status.HTTP_200_OK)
        
class DeleteEstimateAPI(APIView):
    def post(self, request):
        estimate_id = request.data.get("estimate_id")
        if not estimate_id:
            return Response({"error": "Estimate ID required"}, status=status.HTTP_400_BAD_REQUEST)
        
        from .models import CeilingEstimate
        try:
            estimate = CeilingEstimate.objects.get(id=estimate_id)
            estimate.delete()
            return Response({"message": "Estimate deleted successfully"}, status=status.HTTP_200_OK)
        except CeilingEstimate.DoesNotExist:
            return Response({"error": "Estimate not found"}, status=status.HTTP_404_NOT_FOUND)

class CalculateAPI(APIView):
    def post(self, request):
        data = request.data
        items = []
        state_name = None
        city_name = None

        # 1. Normalize data structure (Android sends dict, Web sends list)
        if isinstance(data, dict):
            state_name = data.get('state')
            city_name = data.get('city')
            items = data.get('items', [])
            # Fallback for single item dict
            if not items and 'work_type' in data:
                items = [data]
        elif isinstance(data, list):
            items = data
            if len(items) > 0:
                state_name = items[0].get('state')
                city_name = items[0].get('city')

        # 2. Extract location and calculate multiplier
        ai_multiplier = 1.0
        if state_name and city_name:
            # Using "metro" as default city type for AI multiplier
            ai_multiplier = predict_cost_multiplier(
                state=state_name,
                city_type="metro"
            )
        else:
            # Fallback to provided multiplier if any
            if items:
                ai_multiplier = float(items[0].get('multiplier', 1.0))

        # 3. Clean items (strip metadata and alias width->height)
        for item in items:
            item.pop('state', None)
            item.pop('city', None)
            if 'width' in item and 'height' not in item:
                item['height'] = item['width']
            
            # Supporting multiple aliases for package ID (e.g., from Android packageId)
            if 'package' not in item:
                if 'packageId' in item:
                    item['package'] = item['packageId']
                elif 'package_id' in item:
                    item['package'] = item['package_id']

        serializer = CeilingEstimateSerializer(data=items, many=True)
        
        if serializer.is_valid():
            # 3. Extract user_id
            user_id = None
            if isinstance(data, list) and len(data) > 0:
                user_id = data[0].get('user_id')
            elif isinstance(data, dict):
                user_id = data.get('user_id')
                # Check inside items if not at top level (e.g., for InteriorCalculateRequest)
                if not user_id and items:
                    user_id = items[0].get('user_id')

            # 4. PASS THE CALCULATED MULTIPLIER AND USER TO SAVE
            instances = serializer.save(multiplier=ai_multiplier, user_id=user_id)            
            room_summary = defaultdict(lambda: {"total": 0.0, "items": []})
            grand_total = 0.0

            for item in instances:
                room = item.customer_name
                
                # Use the cost directly from the saved instance (which now includes multiplier)
                # Ensure your model's save() method is: self.total_cost = base_sqft_cost * self.multiplier
                final_cost = float(item.total_cost)
                
                room_summary[room]["total"] += final_cost
                room_summary[room]["items"].append({
                    "work_name": item.work_type,
                    "item_cost": round(final_cost, 2)
                })
                grand_total += final_cost

            final_list = []
            for room_name, room_data in room_summary.items():
                final_list.append({
                    "room_name": room_name,
                    "room_total_cost": round(room_data["total"], 2),
                    "items": room_data["items"]
                })

            return Response({
                "rooms": final_list,
                "ai_multiplier_applied": ai_multiplier,
                "overall_grand_total": round(grand_total, 2)
            }, status=status.HTTP_201_CREATED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)