from fastapi import APIRouter, Response

router = APIRouter()


ODATA_METADATA = """<?xml version="1.0" encoding="utf-8"?>
<edmx:Edmx
    Version="1.0"
    xmlns:edmx="http://schemas.microsoft.com/ado/2007/06/edmx"
    xmlns:m="http://schemas.microsoft.com/ado/2007/08/dataservices/metadata">

    <edmx:DataServices m:DataServiceVersion="2.0">

        <Schema
            Namespace="SAPMM"
            xmlns="http://schemas.microsoft.com/ado/2008/09/edm"
            xmlns:sap="http://www.sap.com/Protocols/SAPData">

            <EntityType Name="Material">
                <Key>
                    <PropertyRef Name="material_id"/>
                </Key>
                <Property Name="material_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_code" Type="Edm.String" Nullable="false"/>
                <Property Name="material_name" Type="Edm.String" Nullable="false"/>
                <Property Name="material_type" Type="Edm.String" Nullable="false"/>
                <Property Name="base_unit" Type="Edm.String" Nullable="false"/>
                <Property Name="description" Type="Edm.String" Nullable="true"/>
                <Property Name="status" Type="Edm.String" Nullable="false"/>
                <Property Name="created_at" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="updated_at" Type="Edm.DateTime" Nullable="true"/>
            </EntityType>

            <EntityType Name="Vendor">
                <Key>
                    <PropertyRef Name="vendor_id"/>
                </Key>
                <Property Name="vendor_id" Type="Edm.String" Nullable="false"/>
                <Property Name="vendor_code" Type="Edm.String" Nullable="false"/>
                <Property Name="vendor_name" Type="Edm.String" Nullable="false"/>
                <Property Name="email" Type="Edm.String" Nullable="true"/>
                <Property Name="phone" Type="Edm.String" Nullable="true"/>
                <Property Name="address" Type="Edm.String" Nullable="true"/>
                <Property Name="country" Type="Edm.String" Nullable="true"/>
                <Property Name="status" Type="Edm.String" Nullable="false"/>
                <Property Name="created_at" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="updated_at" Type="Edm.DateTime" Nullable="true"/>
            </EntityType>

            <EntityType Name="PurchaseRequisition">
                <Key>
                    <PropertyRef Name="purchase_requisition_id"/>
                </Key>
                <Property Name="purchase_requisition_id" Type="Edm.String" Nullable="false"/>
                <Property Name="requisition_type" Type="Edm.String" Nullable="false"/>
                <Property Name="requested_by" Type="Edm.String" Nullable="false"/>
                <Property Name="plant_code" Type="Edm.String" Nullable="false"/>
                <Property Name="required_date" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="description" Type="Edm.String" Nullable="true"/>
                <Property Name="status" Type="Edm.String" Nullable="false"/>
                <Property Name="created_at" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="updated_at" Type="Edm.DateTime" Nullable="true"/>
                <Property Name="approved_by" Type="Edm.String" Nullable="true"/>
                <Property Name="approved_at" Type="Edm.DateTime" Nullable="true"/>
                <Property Name="rejected_by" Type="Edm.String" Nullable="true"/>
                <Property Name="rejected_at" Type="Edm.DateTime" Nullable="true"/>
                <Property Name="rejection_reason" Type="Edm.String" Nullable="true"/>
            </EntityType>

            <EntityType Name="PurchaseRequisitionItem">
                <Key>
                    <PropertyRef Name="purchase_requisition_item_id"/>
                </Key>
                <Property Name="purchase_requisition_item_id" Type="Edm.String" Nullable="false"/>
                <Property Name="purchase_requisition_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_code" Type="Edm.String" Nullable="false"/>
                <Property Name="material_name" Type="Edm.String" Nullable="false"/>
                <Property Name="quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="unit" Type="Edm.String" Nullable="false"/>
                <Property Name="storage_location_code" Type="Edm.String" Nullable="true"/>
                <Property Name="item_text" Type="Edm.String" Nullable="true"/>
            </EntityType>

            <EntityType Name="PurchaseOrder">
                <Key>
                    <PropertyRef Name="purchase_order_id"/>
                </Key>
                <Property Name="purchase_order_id" Type="Edm.String" Nullable="false"/>
                <Property Name="purchase_requisition_id" Type="Edm.String" Nullable="false"/>
                <Property Name="vendor_id" Type="Edm.String" Nullable="false"/>
                <Property Name="vendor_code" Type="Edm.String" Nullable="false"/>
                <Property Name="vendor_name" Type="Edm.String" Nullable="false"/>
                <Property Name="purchasing_organization" Type="Edm.String" Nullable="false"/>
                <Property Name="purchasing_group" Type="Edm.String" Nullable="false"/>
                <Property Name="company_code" Type="Edm.String" Nullable="false"/>
                <Property Name="order_date" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="delivery_date" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="currency" Type="Edm.String" Nullable="false"/>
                <Property Name="description" Type="Edm.String" Nullable="true"/>
                <Property Name="total_amount" Type="Edm.Double" Nullable="false"/>
                <Property Name="status" Type="Edm.String" Nullable="false"/>
                <Property Name="created_at" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="updated_at" Type="Edm.DateTime" Nullable="true"/>
            </EntityType>

            <EntityType Name="PurchaseOrderItem">
                <Key>
                    <PropertyRef Name="purchase_order_item_id"/>
                </Key>
                <Property Name="purchase_order_item_id" Type="Edm.String" Nullable="false"/>
                <Property Name="purchase_order_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_code" Type="Edm.String" Nullable="false"/>
                <Property Name="material_name" Type="Edm.String" Nullable="false"/>
                <Property Name="quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="unit" Type="Edm.String" Nullable="false"/>
                <Property Name="unit_price" Type="Edm.Double" Nullable="false"/>
                <Property Name="total_price" Type="Edm.Double" Nullable="false"/>
                <Property Name="storage_location_code" Type="Edm.String" Nullable="true"/>
                <Property Name="item_text" Type="Edm.String" Nullable="true"/>
                <Property Name="received_quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="remaining_quantity" Type="Edm.Double" Nullable="false"/>
            </EntityType>

            <EntityType Name="GoodsReceipt">
                <Key>
                    <PropertyRef Name="goods_receipt_id"/>
                </Key>
                <Property Name="goods_receipt_id" Type="Edm.String" Nullable="false"/>
                <Property Name="purchase_order_id" Type="Edm.String" Nullable="false"/>
                <Property Name="received_by" Type="Edm.String" Nullable="false"/>
                <Property Name="posting_date" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="delivery_note" Type="Edm.String" Nullable="true"/>
                <Property Name="description" Type="Edm.String" Nullable="true"/>
                <Property Name="created_at" Type="Edm.DateTime" Nullable="false"/>
            </EntityType>

            <EntityType Name="GoodsReceiptItem">
                <Key>
                    <PropertyRef Name="goods_receipt_item_id"/>
                </Key>
                <Property Name="goods_receipt_item_id" Type="Edm.String" Nullable="false"/>
                <Property Name="goods_receipt_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_code" Type="Edm.String" Nullable="false"/>
                <Property Name="material_name" Type="Edm.String" Nullable="false"/>
                <Property Name="quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="unit" Type="Edm.String" Nullable="false"/>
                <Property Name="storage_location_code" Type="Edm.String" Nullable="true"/>
                <Property Name="plant_code" Type="Edm.String" Nullable="false"/>
                <Property Name="item_text" Type="Edm.String" Nullable="true"/>
                <Property Name="purchase_order_item_quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="remaining_quantity_after_receipt" Type="Edm.Double" Nullable="false"/>
            </EntityType>

            <EntityType Name="Inventory">
                <Key>
                    <PropertyRef Name="inventory_id"/>
                </Key>
                <Property Name="inventory_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_code" Type="Edm.String" Nullable="false"/>
                <Property Name="material_name" Type="Edm.String" Nullable="false"/>
                <Property Name="plant_code" Type="Edm.String" Nullable="false"/>
                <Property Name="storage_location_code" Type="Edm.String" Nullable="true"/>
                <Property Name="quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="unit" Type="Edm.String" Nullable="false"/>
                <Property Name="updated_at" Type="Edm.DateTime" Nullable="false"/>
            </EntityType>

            <EntityType Name="GoodsMovement">
                <Key>
                    <PropertyRef Name="goods_movement_id"/>
                </Key>
                <Property Name="goods_movement_id" Type="Edm.String" Nullable="false"/>
                <Property Name="movement_type" Type="Edm.String" Nullable="false"/>
                <Property Name="movement_date" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="reference_document" Type="Edm.String" Nullable="true"/>
                <Property Name="performed_by" Type="Edm.String" Nullable="false"/>
                <Property Name="description" Type="Edm.String" Nullable="true"/>
                <Property Name="material_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_code" Type="Edm.String" Nullable="false"/>
                <Property Name="material_name" Type="Edm.String" Nullable="false"/>
                <Property Name="plant_code" Type="Edm.String" Nullable="false"/>
                <Property Name="storage_location_code" Type="Edm.String" Nullable="true"/>
                <Property Name="quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="unit" Type="Edm.String" Nullable="false"/>
                <Property Name="created_at" Type="Edm.DateTime" Nullable="false"/>
            </EntityType>

            <EntityType Name="StockTransfer">
                <Key>
                    <PropertyRef Name="stock_transfer_id"/>
                </Key>
                <Property Name="stock_transfer_id" Type="Edm.String" Nullable="false"/>
                <Property Name="transfer_date" Type="Edm.DateTime" Nullable="false"/>
                <Property Name="material_id" Type="Edm.String" Nullable="false"/>
                <Property Name="material_code" Type="Edm.String" Nullable="false"/>
                <Property Name="material_name" Type="Edm.String" Nullable="false"/>
                <Property Name="source_plant_code" Type="Edm.String" Nullable="false"/>
                <Property Name="source_storage_location_code" Type="Edm.String" Nullable="false"/>
                <Property Name="destination_plant_code" Type="Edm.String" Nullable="false"/>
                <Property Name="destination_storage_location_code" Type="Edm.String" Nullable="false"/>
                <Property Name="quantity" Type="Edm.Double" Nullable="false"/>
                <Property Name="unit" Type="Edm.String" Nullable="false"/>
                <Property Name="transferred_by" Type="Edm.String" Nullable="false"/>
                <Property Name="reference_document" Type="Edm.String" Nullable="true"/>
                <Property Name="description" Type="Edm.String" Nullable="true"/>
                <Property Name="created_at" Type="Edm.DateTime" Nullable="false"/>
            </EntityType>

            <Association Name="PurchaseRequisitionItems">
                <End Type="SAPMM.PurchaseRequisition" Role="PurchaseRequisition" Multiplicity="1"/>
                <End Type="SAPMM.PurchaseRequisitionItem" Role="Items" Multiplicity="*"/>
            </Association>

            <Association Name="PurchaseOrderItems">
                <End Type="SAPMM.PurchaseOrder" Role="PurchaseOrder" Multiplicity="1"/>
                <End Type="SAPMM.PurchaseOrderItem" Role="Items" Multiplicity="*"/>
            </Association>

            <Association Name="GoodsReceiptItems">
                <End Type="SAPMM.GoodsReceipt" Role="GoodsReceipt" Multiplicity="1"/>
                <End Type="SAPMM.GoodsReceiptItem" Role="Items" Multiplicity="*"/>
            </Association>

            <EntityContainer Name="SAPMMEntities" m:IsDefaultEntityContainer="true">
                <EntitySet Name="Materials" EntityType="SAPMM.Material"/>
                <EntitySet Name="Vendors" EntityType="SAPMM.Vendor"/>
                <EntitySet Name="PurchaseRequisitions" EntityType="SAPMM.PurchaseRequisition"/>
                <EntitySet Name="PurchaseRequisitionItems" EntityType="SAPMM.PurchaseRequisitionItem"/>
                <EntitySet Name="PurchaseOrders" EntityType="SAPMM.PurchaseOrder"/>
                <EntitySet Name="PurchaseOrderItems" EntityType="SAPMM.PurchaseOrderItem"/>
                <EntitySet Name="GoodsReceipts" EntityType="SAPMM.GoodsReceipt"/>
                <EntitySet Name="GoodsReceiptItems" EntityType="SAPMM.GoodsReceiptItem"/>
                <EntitySet Name="Inventory" EntityType="SAPMM.Inventory"/>
                <EntitySet Name="GoodsMovements" EntityType="SAPMM.GoodsMovement"/>
                <EntitySet Name="StockTransfers" EntityType="SAPMM.StockTransfer"/>

                <AssociationSet Name="PurchaseRequisitionItemsSet" Association="SAPMM.PurchaseRequisitionItems">
                    <End Role="PurchaseRequisition" EntitySet="PurchaseRequisitions"/>
                    <End Role="Items" EntitySet="PurchaseRequisitionItems"/>
                </AssociationSet>

                <AssociationSet Name="PurchaseOrderItemsSet" Association="SAPMM.PurchaseOrderItems">
                    <End Role="PurchaseOrder" EntitySet="PurchaseOrders"/>
                    <End Role="Items" EntitySet="PurchaseOrderItems"/>
                </AssociationSet>

                <AssociationSet Name="GoodsReceiptItemsSet" Association="SAPMM.GoodsReceiptItems">
                    <End Role="GoodsReceipt" EntitySet="GoodsReceipts"/>
                    <End Role="Items" EntitySet="GoodsReceiptItems"/>
                </AssociationSet>
            </EntityContainer>

        </Schema>
    </edmx:DataServices>
</edmx:Edmx>
"""


@router.get("/$metadata", tags=["OData V2"])
def get_metadata():
    return Response(
        content=ODATA_METADATA,
        media_type="application/xml",
        headers={
            "DataServiceVersion": "2.0",
            "Cache-Control": "no-cache",
        },
    )
